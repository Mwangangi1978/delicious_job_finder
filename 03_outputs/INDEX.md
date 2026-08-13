# INDEX — 03_outputs

Takes the source of truth and a scored lead, returns tailored artifacts.
This is the only module that calls an LLM.

| File | What it is |
|---|---|
| `llm.py` | Provider wrapper. Supports `anthropic` and `mistral`, with optional `LLM_PROVIDER` override. One function: `complete(system, prompt)`. |
| `generate.py` | Entry point. Reads `02_leadgen/data/leads.json`, writes one folder per lead. |
| `prompts/system.md` | The binding rules: never invent experience, write in his voice, banned phrasings, length caps. Loaded as the system prompt for every call. |
| `prompts/brief.md` | Task prompt → `brief.md` (why it scored, what to emphasise, the gap, the specific) |
| `prompts/resume.md` | Task prompt → `resume.md` (a subset of the master resume, reordered) |
| `prompts/cover_letter.md` | Task prompt → `cover_letter.md` (≤250 words) |
| `prompts/post.md` | Task prompt → `post.md` (≤200 words, publishable on its own) |
| `prompts/recommendations.md` | Task prompt → `_recommendations/oss.md` + `problems.md` |
| `generated/<slug>/` | Output, one folder per lead: `lead.json`, `brief.md`, `resume.md`, `cover_letter.md`, `post.md` |
| `generated/_recommendations/` | Output, once per run: OSS PR targets and problems to solve |
| `test_banned.py` | Offline test for the AI-register filter. `python test_banned.py` |

## The banned-phrase check

`generate.py` runs a regex over every generated artifact and prints a warning
when the model slips into the AI register ("excited to apply", "leverage",
"seamless", "it's not just…"). It warns rather than blocks — the point is that
you see it before you send it. If a phrase keeps appearing, add it to `BANNED`
in `generate.py` *and* to the ban list in
`01_source_of_truth/writing_style.md`. Both, or they drift apart.

## Adding an artifact type

Write `prompts/<name>.md`, add a row to `ARTIFACTS` in `generate.py`, add a row
to the table above.
