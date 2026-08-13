"""Module 04: deliver the generated artifacts to a human.

Two paths:
  1. A contact email exists  → send over Gmail SMTP with an app password.
  2. No contact email        → write a ready-to-paste draft to outbox/.

Dry-run by default. Nothing leaves this machine without `--send`.
"""

from __future__ import annotations

import argparse
import json
import os
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

HERE = Path(__file__).parent
ROOT = HERE.parent
GENERATED = ROOT / "03_outputs" / "generated"
OUTBOX = HERE / "outbox"
LOG = HERE / "sent_log.json"

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD", "")
FROM_NAME = os.getenv("FROM_NAME", "Denis K. Mwangangi")
RESUME_PDF = ROOT / "01_source_of_truth" / "Denis_K_Mwangangi_Resume.pdf"


def load_pack(folder: Path) -> dict | None:
    lead_file = folder / "lead.json"
    letter = folder / "cover_letter.md"
    if not lead_file.exists() or not letter.exists():
        return None
    return {
        "folder": folder,
        "lead": json.loads(lead_file.read_text()),
        "cover_letter": letter.read_text().strip(),
        "resume": (folder / "resume.md").read_text().strip() if (folder / "resume.md").exists() else "",
    }


def subject_for(lead: dict) -> str:
    title = (lead.get("title") or "the role").strip()
    return f"{title} — Denis Mwangangi (GTM engineer, Nairobi)"


def build_message(pack: dict) -> EmailMessage:
    lead = pack["lead"]
    msg = EmailMessage()
    msg["From"] = f"{FROM_NAME} <{SMTP_USER}>"
    msg["To"] = lead["contact_email"]
    msg["Subject"] = subject_for(lead)
    body = pack["cover_letter"]
    if lead.get("url"):
        body += f"\n\n(Re: {lead['url']})"
    msg.set_content(body)

    if RESUME_PDF.exists():
        msg.add_attachment(
            RESUME_PDF.read_bytes(),
            maintype="application",
            subtype="pdf",
            filename="Denis_K_Mwangangi_Resume.pdf",
        )
    return msg


def write_draft(pack: dict) -> Path:
    OUTBOX.mkdir(exist_ok=True)
    lead = pack["lead"]
    path = OUTBOX / f"{pack['folder'].name}.md"
    path.write_text(
        f"""# {lead.get('company')} — {lead.get('title')}

- **Score:** {lead.get('iep_score')} ({lead.get('bucket')})
- **Apply at:** {lead.get('url')}
- **Contact:** {lead.get('contact_email') or 'none found — apply through the link'}
- **Subject line:** {subject_for(lead)}

## Cover letter

{pack['cover_letter']}

## Tailored resume

{pack['resume']}
"""
    )
    return path


def append_log(entry: dict) -> None:
    log = json.loads(LOG.read_text()) if LOG.exists() else []
    log.append(entry)
    LOG.write_text(json.dumps(log, indent=2))


def already_sent(lead_id: str) -> bool:
    if not LOG.exists():
        return False
    return any(e.get("lead_id") == lead_id and e.get("sent") for e in json.loads(LOG.read_text()))


def main(send: bool = False, limit: int = 20) -> None:
    if not GENERATED.exists():
        raise SystemExit("Nothing in 03_outputs/generated/. Run `python run.py outputs` first.")

    packs = []
    for folder in sorted(GENERATED.iterdir()):
        if not folder.is_dir() or folder.name.startswith("_"):
            continue
        pack = load_pack(folder)
        if pack:
            packs.append(pack)

    if send and not (SMTP_USER and SMTP_APP_PASSWORD):
        raise SystemExit("--send needs SMTP_USER and SMTP_APP_PASSWORD in .env")

    server = None
    if send:
        server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT)
        server.login(SMTP_USER, SMTP_APP_PASSWORD)

    sent = drafted = skipped = 0
    for pack in packs[:limit]:
        lead = pack["lead"]
        email = lead.get("contact_email")
        draft = write_draft(pack)

        if not email:
            print(f"  ✎ draft   {lead.get('company')} — no email, apply at {lead.get('url')}")
            drafted += 1
            continue

        if already_sent(lead.get("id", "")):
            print(f"  · skip    {lead.get('company')} — already sent")
            skipped += 1
            continue

        msg = build_message(pack)
        if not send:
            print(f"  ○ dry-run {lead.get('company')} → {email}  |  {msg['Subject']}")
            drafted += 1
            continue

        server.send_message(msg)
        append_log({
            "lead_id": lead.get("id"),
            "company": lead.get("company"),
            "title": lead.get("title"),
            "to": email,
            "sent": True,
            "at": datetime.now(timezone.utc).isoformat(),
        })
        print(f"  ✔ sent    {lead.get('company')} → {email}")
        sent += 1

    if server:
        server.quit()

    print(f"\n{sent} sent · {drafted} drafted to outbox/ · {skipped} skipped")
    if not send:
        print("Dry run. Re-run with --send to actually deliver.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="actually send (default is dry-run)")
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args()
    main(send=args.send, limit=args.limit)
