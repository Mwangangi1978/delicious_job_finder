# INDEX — 01_source_of_truth

The only module that holds facts. Read-only to the rest of the pipeline.
Every downstream artifact must trace back to a line in one of these files.

| File | What it is | Used by |
|---|---|---|
| `profile.md` | Identity, positioning, what I want, constraints (location, availability, comp) | `03_outputs` — framing |
| `resume_master.md` | The full, untrimmed record: roles, projects, numbers, tools. Superset of any tailored resume. | `03_outputs` — resume + cover letter |
| `writing_style.md` | Voice rules derived from denismwangangi.com. Tells to keep, patterns to ban. | `03_outputs` — every generated artifact |
| `iep.md` | Ideal Employer Profile + the scoring rubric `02_leadgen` uses | `02_leadgen` — scoring; `03_outputs` — framing |
| `examples/silixon_growth_engineer.md` | Worked example of a near-fit employer (right role, wrong location) | `01_source_of_truth` — calibration for the rubric |
| `examples/peeker_technical_qa.md` | Worked example of an adjacent employer (remote, GTM-ecosystem, lower fit on title) | calibration for the rubric |
| `loader.py` | Concatenates this folder into one context string for `03_outputs` | `03_outputs/generate.py` |

## Adding to this folder

Drop the file in, add a row above, say what it is for. If it is a past cover
letter or a piece of work product, put it under `examples/` and note whether it
is a *positive* example (write more like this) or a *calibration* example
(this is what a good-fit employer looks like).
