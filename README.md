# GTM Application Engine

A four-module pipeline that turns *everything true about me* plus *a list of
ideal employers* into tailored applications, public posts, and a weekly list of
open-source PRs and problems to solve.

Built for GTM Engineering / Growth Engineering roles, remote, full or part time.

```
┌─────────────────────┐
│ 01_source_of_truth  │  resume, writing style, IEP, past work
└──────────┬──────────┘
           │
           │        ┌─────────────────────┐
           │        │ 02_leadgen          │  4 free job APIs → IEP scoring
           │        └──────────┬──────────┘
           │                   │
           ▼                   ▼
        ┌─────────────────────────────┐
        │ 03_outputs                  │  LLM: resume, cover letter,
        │                             │  post, OSS + problem recs
        └──────────────┬──────────────┘
                       │
                       ▼
        ┌─────────────────────────────┐
        │ 04_outbound                 │  SMTP send / draft to outbox
        └─────────────────────────────┘
```

## Quickstart

```bash
git clone <this repo> && cd gtm-engine
pip install -r requirements.txt
cp .env.example .env
# choose ONE provider:
#   - Anthropic Claude: set ANTHROPIC_API_KEY and optionally LLM_PROVIDER=anthropic
#   - Mistral: set MISTRAL_API_KEY and optionally LLM_PROVIDER=mistral
# Mistral open model examples: open-mistral-nemo, mistral-small-latest,
# mistral-large-latest
python run.py all
```

Module 2 needs no API keys at all — it reads four public job APIs
(Remotive, RemoteOK, Arbeitnow, Hacker News "Who is hiring"). Clone and run.

### Provider selection

The pipeline supports either Anthropic Claude or Mistral. If you do not set
`LLM_PROVIDER`, it auto-selects whichever API key is present. If both are set,
Anthropic wins by default unless you force `LLM_PROVIDER=mistral`.

```env
# Anthropic path
ANTHROPIC_API_KEY=...
ANTHROPIC_MODEL=claude-sonnet-4-5
LLM_PROVIDER=anthropic

# Mistral path
MISTRAL_API_KEY=...
MISTRAL_MODEL=open-mistral-nemo
LLM_PROVIDER=mistral
```

The Mistral option is the better fit if you want to use a Mistral-hosted open
weights model instead of Claude.

## What each module does

**`01_source_of_truth/`** — the only place facts live. Master resume, writing
style guide derived from denismwangangi.com, the Ideal Employer Profile with a
scoring rubric, and worked examples of employers that fit. Everything
downstream reads from here; nothing writes to it.

**`02_leadgen/`** — fetches remote roles from four public APIs, filters to GTM
/ growth / forward-deployed titles, scores each against the IEP rubric, and
writes ranked leads to `data/leads.json`.

**`03_outputs/`** — for each high-scoring lead, calls an LLM with the source of
truth and the job description and produces a tailored resume, cover letter,
public post, and a brief. Once per run it also produces OSS PR targets and a
problem set.

**`04_outbound/`** — sends via Gmail SMTP app password where a contact email
exists, otherwise writes a ready-to-paste draft. Dry-run by default.

## Design notes

Lead generation deliberately uses keyless public APIs rather than a paid
scraper. It means anyone can clone this repo and get real leads in one command,
and it removes the single most common source of demo failure. An Apify X
scraper is the obvious second source and slots in as another function in
`02_leadgen/sources.py` returning the same dict shape.

See `CLAUDE.md` for the module contracts and generation rules.
