# CLAUDE.md — Operating Manual for the GTM Application Engine

This file tells any agent (or human) how the four modules relate, what each one
owns, and what it is forbidden from doing. Read this before touching anything.

## Purpose

Maximise a small set of KPIs as fast as possible:

| KPI | Owning module |
|---|---|
| Application volume | `02_leadgen` → `04_outbound` |
| Tailored public posts published | `03_outputs` |
| Open source repositories contributed to | `03_outputs` |
| Problems solved (to sharpen the mental model) | `03_outputs` |

Target roles: **GTM Engineering / Growth Engineering / Forward-Deployed
Engineering**, remote, full-time or part-time.

## The four modules

```
01_source_of_truth   →   everything true about Denis. Read-only to the pipeline.
02_leadgen           →   finds ideal employers. Writes leads.json.
03_outputs           →   source_of_truth × lead  →  tailored artifacts.
04_outbound          →   delivers those artifacts to a human.
```

Data flows in exactly one direction. A module never reaches backwards.

### Contracts between modules

`02_leadgen` writes `02_leadgen/data/leads.json`:

```json
[{
  "id": "remotive-1234567",
  "source": "remotive",
  "company": "Acme",
  "title": "Growth Engineer",
  "location": "Remote (Worldwide)",
  "url": "https://...",
  "description": "...",
  "employment_type": "full_time",
  "posted_at": "2026-08-12",
  "contact_email": "founder@acme.com | null",
  "iep_score": 78,
  "iep_reasons": ["remote-first", "seed stage", "GTM title match"]
}]
```

`03_outputs` writes, per lead, into `03_outputs/generated/<company-slug>/`:

```
resume.md         tailored resume
cover_letter.md   tailored cover letter
post.md           public post about the problem space
brief.md          why this lead scored, what to emphasise
```

and once per run, into `03_outputs/generated/_recommendations/`:

```
oss.md            which repos to open a PR against, and what the PR should be
problems.md       which problems to solve this week to stay sharp
```

`04_outbound` reads `03_outputs/generated/` and either sends email over SMTP or
writes a ready-to-paste draft into `04_outbound/outbox/`.

## Rules for generation (`03_outputs`)

1. **Never invent experience.** Everything in a resume or cover letter must
   trace to a line in `01_source_of_truth/`. If the lead wants something Denis
   has not done, say what is adjacent and true. Do not bridge the gap with
   fiction.
2. **Write in Denis's voice**, defined in `01_source_of_truth/writing_style.md`.
   The tells to preserve: short declaratives next to long ones, em-dashes used
   as thinking-aloud, concrete over abstract, no throat-clearing.
3. **Ban the AI register.** No "I'm excited to apply", no "passionate about",
   no "leverage", no "delve", no tricolons, no "it's not X — it's Y". A cover
   letter that opens with "I am writing to express my interest" is a failure.
4. **One specific thing per artifact.** Every cover letter must contain at
   least one observation about the company that could not have been written
   about any other company.
5. Length: cover letter ≤ 250 words. Post ≤ 200 words. Resume ≤ 1 page.

## Running it

```bash
pip install -r requirements.txt
cp .env.example .env      # fill in ANTHROPIC_API_KEY
python run.py leads       # module 2
python run.py outputs     # module 3
python run.py outbound    # module 4 (dry-run unless --send)
python run.py all
```

## Index files

Every module folder contains an `INDEX.md` accounting for each file in it and
what that file is for. If you add a file, add its row. An unlisted file is a
bug.
