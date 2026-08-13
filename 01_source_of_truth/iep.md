# Ideal Employer Profile (IEP)

The GTM equivalent of an ICP. `02_leadgen/score.py` implements the rubric at
the bottom of this file; this prose section is what a human (or an LLM doing a
second-pass judgement) should read.

## The shape of the company

**Stage: pre-seed to Series A.** Ideally just-funded. A company that has raised
a first round has money to hire and no process yet, which is where a generalist
who ships is worth the most. siliXon — two co-founders, $1.5M raised, hiring
their first engineer — is the archetype.

**Size: 2–50 people.** Below 50 the growth function is not yet a department, so
the job is still "own the number" rather than "own a channel".

**Remote.** Hard requirement. Nairobi-based (UTC+3), so remote-worldwide or
EMEA-overlapping remote. A company with a track record of hiring globally
scores higher than one that says "remote (US only)". This is the single filter
that disqualifies the most otherwise-perfect roles — siliXon is a 90% fit that
fails here on location alone.

**Founder-led hiring.** A named person with a real email address in the posting
("Email me at mihai@silixon.io", "Email conrad@peeker.ai") is worth more than
a perfect role behind a Greenhouse form. It is the difference between an
application and a conversation.

**AI-native.** The company uses frontier model SDKs in the product or in its
own workflows, and expects the same of the hire. Postings that name Anthropic /
OpenAI SDKs, MCP, agent frameworks, Cursor, or "we expect you to automate your
own job" are the strongest signal in the whole rubric.

## The shape of the role

**Titles that fit, in order:** GTM Engineer, Growth Engineer, Forward-Deployed
Engineer, Solutions Engineer, Founding/Technical AE with a build component,
Automation Engineer, Technical Customer Success where the posting expects
scripting.

**Titles that look close but are not:** Growth Marketer (no code),
Sales Engineer at enterprise scale (demo-driving, not building),
SDR (no technical surface), pure Backend/Frontend Engineer (no GTM surface).

**Work that fits:** funnel instrumentation and event tracking, lifecycle and
outbound automation, landing pages and signup flows, API integrations between
GTM tools, internal tooling for sales and support, agentic workflows against
CRM/sequencer/email APIs, turning a manual process into a script.

**Stack overlap:** Python, TypeScript/React, Postgres/Supabase, PostHog, n8n /
Make / Zapier, Stripe, Resend/SendGrid, Smartlead/Instantly-class sequencers,
Anthropic/OpenAI SDKs, MCP.

**Employment type:** full-time preferred, part-time and contract accepted.
Part-time is a *feature* of a lead, not a penalty — it allows stacking.

## Deal-breakers

- On-site or hybrid with required relocation *(this is the siliXon failure)*
- "Remote — US only" / "must be authorised to work in the US"
- No technical component to the role at all
- Enterprise sales orgs with 6-month ramp and no build surface
- Roles requiring 5+ years of experience in a named enterprise stack

## Soft negatives

- No named human anywhere in the posting
- Posted >30 days ago
- Compensation clearly below market for the technical bar *(Peeker's
  $750–1k/month for a role demanding API fluency and multi-platform QA is the
  example — worth applying to, not worth prioritising)*

## Scoring rubric

Implemented in `02_leadgen/score.py`. Maximum 100.

| Signal | Points | How it is detected |
|---|---:|---|
| Title is a core-fit GTM/growth/FDE title | 30 | title regex, tier 1 |
| Title is adjacent (solutions, automation, technical CS, founding eng at seed) | 15 | title regex, tier 2 |
| Remote, worldwide or EMEA-friendly | 20 | location/text, no US-only phrasing |
| Early stage signal (seed, pre-seed, founding, first hire, "we just raised") | 15 | description keywords |
| AI-native signal (Anthropic/OpenAI SDK, MCP, agents, LLM, Cursor) | 15 | description keywords |
| Contact email present in the posting | 10 | regex over description |
| GTM stack overlap (PostHog, n8n, Zapier, Stripe, Supabase, HubSpot, sequencers) | 10 | description keywords |
| Posted within 14 days | 5 | posted_at |
| **Penalty** — no remote signal anywhere | −40 | silence about location is not evidence of remote |
| **Penalty** — says remote *and* names a restriction ("Remote — US only") | −15 | location/text |
| **Penalty** — 5+ years experience required | −15 | description regex |
| **Penalty** — no technical surface in the posting at all | −10 | stack/verb regex |
| **Disqualifier** — bound to a city or country with no remote signal | → 0 | `REMOTE_RESTRICTED` or `CITY_BOUND` matches and nothing says remote |

Location is a gate, not a deduction. A role bound to a city scores 0 however
good the rest of the posting is — otherwise siliXon (100 points of role fit)
outranks a real remote lead. `test_score.py` asserts exactly this.

**Thresholds:** ≥60 apply now · 40–59 review by hand · <40 archive.

**Calibration, from `test_score.py`:**

| Example | Score | Bucket |
|---|---:|---|
| Ideal: remote-worldwide seed-stage GTM Engineer, founder's email | 100 | apply |
| Peeker: remote, GTM ecosystem, named contact, adjacent title | 70 | apply |
| Growth Engineer, "Remote — US only", 5+ years | 10 | archive |
| Growth Marketing Manager, remote, no code | 10 | archive |
| siliXon: perfect role, London based | 0 | archive (disqualified) |
