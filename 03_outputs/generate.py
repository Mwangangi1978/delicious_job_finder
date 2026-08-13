"""Module 03: source_of_truth × lead → tailored artifacts.

Reads 02_leadgen/data/leads.json, writes 03_outputs/generated/<slug>/.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "01_source_of_truth"))
sys.path.insert(0, str(HERE))

import loader  # noqa: E402  (01_source_of_truth/loader.py)
import llm  # noqa: E402

PROMPTS = HERE / "prompts"
OUT = HERE / "generated"
LEADS = ROOT / "02_leadgen" / "data" / "leads.json"

ARTIFACTS = {
    "brief.md": "brief.md",
    "resume.md": "resume.md",
    "cover_letter.md": "cover_letter.md",
    "post.md": "post.md",
}

# Cheap guard against the model slipping back into the AI register. Anything
# matching here gets flagged in the run summary so it can be caught by eye.
BANNED = re.compile(
    r"\b(?:excited to (?:apply|join)|thrilled|passionate about|leverag\w*|delve|"
    r"spearhead\w*|seamless\w*|robust|utiliz\w*|i am writing to|"
    r"love the opportunity|deep dive|game[- ]chang\w*|synerg\w*|"
    r"in today's [\w\s]{0,20}(?:landscape|world)|it'?s not just)\b",
    re.I,
)


def banned_hits(text: str) -> list[str]:
    """Phrases from the ban list that made it into generated output."""
    return sorted({m.group(0).lower() for m in BANNED.finditer(text)})


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "unknown").lower()).strip("-")[:50] or "unknown"


def lead_block(lead: dict) -> str:
    return f"""<job_posting>
Company: {lead.get('company')}
Title: {lead.get('title')}
Location: {lead.get('location')}
Employment type: {lead.get('employment_type')}
Source: {lead.get('source')}
URL: {lead.get('url')}
Contact email: {lead.get('contact_email') or 'none found'}
IEP score: {lead.get('iep_score')} ({lead.get('bucket')})
IEP reasons: {'; '.join(lead.get('iep_reasons', []))}

Description:
{lead.get('description')}
</job_posting>"""


def generate_for_lead(lead: dict, context: str, system: str) -> Path:
    folder = OUT / slug(f"{lead.get('company')}-{lead.get('title')}")
    folder.mkdir(parents=True, exist_ok=True)
    folder.joinpath("lead.json").write_text(json.dumps(lead, indent=2))

    posting = lead_block(lead)
    for filename, prompt_file in ARTIFACTS.items():
        task = (PROMPTS / prompt_file).read_text()
        prompt = f"{context}\n\n{posting}\n\n<task>\n{task}\n</task>"
        text = llm.complete(system, prompt, max_tokens=2500)

        flags = banned_hits(text)
        if flags:
            print(f"      ⚠ banned phrasing in {filename}: {', '.join(flags)}")
        folder.joinpath(filename).write_text(text)
        print(f"      ✓ {filename} ({len(text.split())} words)")

    return folder


def generate_recommendations(leads: list[dict], context: str, system: str) -> None:
    folder = OUT / "_recommendations"
    folder.mkdir(parents=True, exist_ok=True)

    summary = "\n".join(
        f"- {l.get('company')} — {l.get('title')} [{l.get('iep_score')}] "
        f"({', '.join(l.get('iep_reasons', [])[:2])})"
        for l in leads[:25]
    )
    task = (PROMPTS / "recommendations.md").read_text()
    prompt = f"{context}\n\n<leads_found_this_run>\n{summary}\n</leads_found_this_run>\n\n<task>\n{task}\n</task>"
    text = llm.complete(system, prompt, max_tokens=3000)

    if "---SPLIT---" in text:
        oss, problems = text.split("---SPLIT---", 1)
    else:
        oss, problems = text, ""
    folder.joinpath("oss.md").write_text(oss.strip())
    folder.joinpath("problems.md").write_text(problems.strip())
    print("      ✓ _recommendations/oss.md, problems.md")


def main(top_n: int = 5, min_score: int = 60) -> None:
    if not LEADS.exists():
        raise SystemExit("No leads.json. Run `python run.py leads` first.")

    leads = json.loads(LEADS.read_text())
    targets = [l for l in leads if l.get("iep_score", 0) >= min_score][:top_n]
    if not targets:
        print(f"No leads scored >= {min_score}. Lower the threshold or widen the sources.")
        return

    context = loader.load()
    system = (PROMPTS / "system.md").read_text()
    print(f"Source of truth: {len(context):,} chars. Provider: {llm.provider()}")

    for i, lead in enumerate(targets, 1):
        print(f"\n  [{i}/{len(targets)}] {lead.get('company')} — {lead.get('title')} ({lead['iep_score']})")
        folder = generate_for_lead(lead, context, system)
        print(f"      → {folder.relative_to(ROOT)}")

    print("\n  recommendations")
    generate_recommendations(leads, context, system)
    print(f"\nDone. {len(targets)} application packs in 03_outputs/generated/")


if __name__ == "__main__":
    main()
