# INDEX — 02_leadgen

Finds ideal employers and scores them against the IEP. Writes `data/leads.json`.
Needs **no API keys** — every source is a public, keyless JSON endpoint.

| File | What it is |
|---|---|
| `sources.py` | One fetcher per job source. Each returns a list of dicts in the shared lead schema (see `CLAUDE.md`). |
| `score.py` | Implements the scoring rubric from `01_source_of_truth/iep.md`. Pure functions, no network. |
| `run.py` | Orchestrates: fetch all sources → dedupe → filter titles → score → sort → write `data/leads.json` |
| `data/leads.json` | Output. Ranked leads. Regenerated on every run; safe to delete. |
| `data/leads.csv` | Same data, flat, for eyeballing in a spreadsheet. |
| `test_score.py` | Offline tests for the rubric, calibrated against siliXon and Peeker. `python test_score.py` |

## Sources

| Source | Endpoint | Key needed |
|---|---|---|
| Remotive | `remotive.com/api/remote-jobs` | no |
| RemoteOK | `remoteok.com/api` | no (needs a User-Agent header) |
| Arbeitnow | `arbeitnow.com/api/job-board-api` | no |
| Hacker News "Who is hiring" | `hn.algolia.com/api/v1` | no |

## Adding a source

Write a function in `sources.py` that returns `list[dict]` in the lead schema
and add it to `SOURCES` at the bottom of that file. `run.py` picks it up
automatically. An Apify X/Twitter scraper drops in here — same shape, plus an
`APIFY_TOKEN` read from the environment, and it should degrade to returning
`[]` rather than raising if the token is missing.
