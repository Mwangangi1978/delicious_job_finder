# INDEX — 04_outbound

Delivers what module 03 generated. Dry-run by default — nothing is sent without
an explicit `--send`.

| File | What it is |
|---|---|
| `send.py` | Entry point. Reads `03_outputs/generated/`, sends via Gmail SMTP where a contact email exists, otherwise writes a draft. |
| `outbox/<slug>.md` | Ready-to-paste draft: subject line, cover letter, tailored resume, apply link. Written for every lead, sent or not. |
| `sent_log.json` | Append-only record of what actually went out. Used to avoid sending twice. Created on first send. |

## Setup

Gmail app password (not the account password):
myaccount.google.com → Security → 2-Step Verification → App passwords.

```
SMTP_USER=mwangangidenis78@gmail.com
SMTP_APP_PASSWORD=xxxxxxxxxxxxxxxx
```

## Running

```bash
python run.py outbound            # dry run — prints what would be sent
python run.py outbound --send     # actually send
```

## Deliberate limits

- **Dry run is the default.** An outbound module that sends on first run is a
  liability, not a feature.
- **Every lead gets a draft**, even ones with an email address. The draft is
  the audit trail, and it is what you paste into a form for the ~70% of leads
  that have no email.
- **`sent_log.json` prevents duplicates.** Re-running after adding new leads
  will not re-mail anyone.
- **The resume PDF is attached, not the markdown.** The markdown resume is for
  pasting into application forms; the PDF is what a human opens.

## Where this goes next

Job-board APIs that accept programmatic applications (Ashby, Greenhouse
Harvest, Lever) slot in here as another delivery path alongside SMTP — same
input, different transport. Keep the dry-run default when you add them.
