"""Score a lead against the Ideal Employer Profile.

The rubric here is the executable version of the table at the bottom of
`01_source_of_truth/iep.md`. If you change one, change the other.

Pure functions. No network, no LLM. Deterministic and testable.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

# --------------------------------------------------------------------------- #
# Title tiers
# --------------------------------------------------------------------------- #
TIER1 = re.compile(
    r"\b("
    r"gtm\s*engineer|go[- ]to[- ]market\s*engineer|"
    r"growth\s*engineer|forward[- ]deployed|"
    r"revenue\s*engineer|marketing\s*engineer"
    r")\b",
    re.I,
)

TIER2 = re.compile(
    r"\b("
    r"solutions?\s*engineer|sales\s*engineer|automation\s*engineer|"
    r"technical\s*(account|customer|success|support)|"
    r"implementation\s*engineer|integration(s)?\s*engineer|"
    r"founding\s*engineer|growth\s*(lead|manager|analyst)|"
    r"lifecycle\s*(marketing|engineer)|marketing\s*(ops|operations)|"
    r"revenue\s*(ops|operations)|sales\s*(ops|operations)|"
    r"technical\s*qa|deliverability"
    r")\b",
    re.I,
)

HARD_NO_TITLE = re.compile(
    r"\b(senior\s*staff|principal|director|vp\b|head\s+of\s+engineering|"
    r"nurse|driver|warehouse|teacher|accountant|recruiter)\b",
    re.I,
)

# --------------------------------------------------------------------------- #
# Signal keyword sets
# --------------------------------------------------------------------------- #
REMOTE_GOOD = re.compile(
    r"\b(remote\s*[-–]?\s*(worldwide|global|anywhere)|worldwide|globally|"
    r"work\s+from\s+anywhere|any\s+time\s*zone|emea|europe|africa|"
    r"fully\s+remote|remote[- ]first)\b",
    re.I,
)

REMOTE_RESTRICTED = re.compile(
    r"\b(us[- ]only|usa\s*only|united\s+states\s+only|"
    r"must\s+be\s+(located|based|authorized|authorised)\s+in\s+the\s+(us|united\s+states)|"
    r"canada\s+only|uk\s+only|eu\s+only\s+citizens|"
    r"on[- ]?site|onsite|in[- ]office|hybrid|relocat)\b",
    re.I,
)

# Case-sensitive on purpose: "London based", "Berlin-based", "based in Austin".
# This is the pattern that catches the siliXon failure mode — a posting that
# never says "on-site", it just names a city.
CITY_BOUND = re.compile(r"\b([A-Z][a-z]{2,}[ -]based|based\s+in\s+[A-Z][a-z]{2,})")

EARLY_STAGE = re.compile(
    r"\b(pre[- ]seed|seed[- ]stage|seed\s+round|series\s+a|"
    r"founding\s+(engineer|team|member)|first\s+(engineering\s+)?hire|"
    r"early[- ]stage|we\s+(just\s+)?raised|yc\s*[swf]?\d|y\s*combinator|"
    r"small\s+team|team\s+of\s+(two|three|four|five|\d{1,2})\b)",
    re.I,
)

AI_NATIVE = re.compile(
    r"\b(anthropic|openai|claude|gpt-?4|gpt-?5|llm|large\s+language\s+model|"
    r"mcp\b|model\s+context\s+protocol|langchain|langgraph|agent(ic)?\s+(framework|workflow)|"
    r"cursor|copilot|prompt\s+engineering|rag\b|vector\s+(db|database)|embeddings)\b",
    re.I,
)

GTM_STACK = re.compile(
    r"\b(posthog|amplitude|mixpanel|segment|hubspot|salesforce|attio|"
    r"clay\.?com|clay\b|apollo\.io|instantly|smartlead|lemlist|outreach\.io|"
    r"salesloft|n8n|zapier|make\.com|airtable|stripe|resend|sendgrid|"
    r"customer\.io|intercom|supabase|webhook|crm)\b",
    re.I,
)

SENIOR_YEARS = re.compile(r"\b([5-9]|1\d)\+?\s*years?\b", re.I)

CODE_SIGNAL = re.compile(
    r"\b(python|typescript|javascript|react|next\.?js|node|sql|postgres|apis?|"
    r"scripts?|scripting|automations?|automate|graphql|webhooks?|codebase)\b",
    re.I,
)

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

PART_TIME = re.compile(r"\b(part[- ]time|contract|freelance|fractional)\b", re.I)


def _hits(pattern: re.Pattern, *texts: str) -> list[str]:
    found = []
    for t in texts:
        for m in pattern.findall(t or ""):
            found.append(m if isinstance(m, str) else m[0])
    return sorted({f.lower() for f in found if f})


def score_lead(lead: dict) -> tuple[int, list[str]]:
    """Return (score 0-100, human-readable reasons)."""
    title = lead.get("title", "") or ""
    desc = lead.get("description", "") or ""
    loc = lead.get("location", "") or ""
    etype = lead.get("employment_type", "") or ""
    blob = f"{title}\n{loc}\n{etype}\n{desc}"

    score = 0
    reasons: list[str] = []

    # --- title ---------------------------------------------------------- #
    if TIER1.search(title):
        score += 30
        reasons.append("core GTM/growth engineering title (+30)")
    elif TIER2.search(title) or TIER1.search(desc[:1500]):
        score += 15
        reasons.append("adjacent technical GTM title (+15)")

    if HARD_NO_TITLE.search(title):
        score -= 25
        reasons.append("title is senior/unrelated (−25)")

    # --- remote ---------------------------------------------------------- #
    # Remote is a hard requirement, so this branch is the one that decides most
    # outcomes: a restriction is a −40, and *no positive remote signal at all*
    # is treated the same way. Silence about location is not evidence of remote.
    geo = f"{loc}\n{desc[:2500]}"
    restricted = REMOTE_RESTRICTED.search(geo) or CITY_BOUND.search(geo)
    remote_ok = bool(REMOTE_GOOD.search(geo)) or "remote" in loc.lower()

    if restricted and not remote_ok:
        # Deal-breaker, not a deduction. A London-based role is a zero however
        # good the rest of the posting is — that is the whole point of the IEP.
        reasons.append(
            f"DISQUALIFIED — location bound to '{restricted.group(0).strip()}' "
            "with no remote signal"
        )
        return 0, reasons
    if restricted:
        score -= 15
        reasons.append(
            f"mixed location signal — says remote but also '{restricted.group(0).strip()}' (−15)"
        )
    elif remote_ok:
        score += 20
        reasons.append("remote and open to non-US candidates (+20)")
    else:
        score -= 40
        reasons.append("no remote signal — remote is a hard requirement (−40)")

    # --- stage ------------------------------------------------------------ #
    if hits := _hits(EARLY_STAGE, blob):
        score += 15
        reasons.append(f"early stage signal: {', '.join(hits[:3])} (+15)")

    # --- AI native --------------------------------------------------------- #
    if hits := _hits(AI_NATIVE, blob):
        score += 15
        reasons.append(f"AI-native: {', '.join(hits[:4])} (+15)")

    # --- contact ----------------------------------------------------------- #
    if lead.get("contact_email") or EMAIL_RE.search(desc):
        score += 10
        reasons.append("direct contact email in posting (+10)")

    # --- stack overlap ----------------------------------------------------- #
    if hits := _hits(GTM_STACK, blob):
        score += 10
        reasons.append(f"GTM stack overlap: {', '.join(hits[:5])} (+10)")

    # --- freshness --------------------------------------------------------- #
    posted = lead.get("posted_at") or ""
    if posted:
        try:
            d = datetime.fromisoformat(posted).date()
            if d >= datetime.now(timezone.utc).date() - timedelta(days=14):
                score += 5
                reasons.append("posted in the last 14 days (+5)")
        except ValueError:
            pass

    # --- penalties --------------------------------------------------------- #
    if SENIOR_YEARS.search(desc[:3000]):
        score -= 15
        reasons.append("asks for 5+ years experience (−15)")

    if not CODE_SIGNAL.search(blob):
        score -= 10
        reasons.append("no technical surface in the posting (−10)")

    if PART_TIME.search(blob):
        reasons.append("part-time / contract — stackable, no score change")

    return max(0, min(100, score)), reasons


def bucket(score: int) -> str:
    if score >= 60:
        return "apply"
    if score >= 40:
        return "review"
    return "archive"


def score_all(leads: list[dict]) -> list[dict]:
    for lead in leads:
        s, why = score_lead(lead)
        lead["iep_score"] = s
        lead["iep_reasons"] = why
        lead["bucket"] = bucket(s)
    return sorted(leads, key=lambda x: x["iep_score"], reverse=True)
