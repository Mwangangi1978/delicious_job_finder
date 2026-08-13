"""Job sources. Every fetcher returns list[dict] in the shared lead schema.

All four sources are public, keyless JSON endpoints, so `python run.py leads`
works on a fresh clone with no setup. A fetcher that fails returns [] and logs
rather than killing the run.
"""

from __future__ import annotations

import html
import re
import time
from datetime import datetime, timedelta, timezone

import requests

UA = {"User-Agent": "gtm-engine/1.0 (job search; +https://denismwangangi.com)"}
TIMEOUT = 25

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TAG_RE = re.compile(r"<[^>]+>")


def _clean(text: str | None, limit: int = 6000) -> str:
    if not text:
        return ""
    text = TAG_RE.sub(" ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def _find_email(*blobs: str) -> str | None:
    for blob in blobs:
        for match in EMAIL_RE.findall(blob or ""):
            # skip obvious noise
            if any(x in match.lower() for x in ("example.com", "sentry.io", ".png", ".jpg")):
                continue
            return match
    return None


def _lead(**kw) -> dict:
    base = {
        "id": "",
        "source": "",
        "company": "",
        "title": "",
        "location": "",
        "url": "",
        "description": "",
        "employment_type": "",
        "posted_at": "",
        "contact_email": None,
    }
    base.update(kw)
    return base


# --------------------------------------------------------------------------- #
# Remotive
# --------------------------------------------------------------------------- #
def fetch_remotive(queries=("growth engineer", "gtm", "solutions engineer", "automation")) -> list[dict]:
    out: list[dict] = []
    for q in queries:
        try:
            r = requests.get(
                "https://remotive.com/api/remote-jobs",
                params={"search": q, "limit": 50},
                headers=UA,
                timeout=TIMEOUT,
            )
            r.raise_for_status()
            jobs = r.json().get("jobs", [])
        except Exception as e:  # noqa: BLE001
            print(f"  ! remotive '{q}' failed: {e}")
            continue

        for j in jobs:
            desc = _clean(j.get("description"))
            out.append(
                _lead(
                    id=f"remotive-{j.get('id')}",
                    source="remotive",
                    company=j.get("company_name", ""),
                    title=j.get("title", ""),
                    location=j.get("candidate_required_location", "") or "Remote",
                    url=j.get("url", ""),
                    description=desc,
                    employment_type=j.get("job_type", ""),
                    posted_at=(j.get("publication_date") or "")[:10],
                    contact_email=_find_email(desc),
                )
            )
        time.sleep(0.4)
    return out


# --------------------------------------------------------------------------- #
# RemoteOK
# --------------------------------------------------------------------------- #
def fetch_remoteok() -> list[dict]:
    try:
        r = requests.get("https://remoteok.com/api", headers=UA, timeout=TIMEOUT)
        r.raise_for_status()
        rows = r.json()
    except Exception as e:  # noqa: BLE001
        print(f"  ! remoteok failed: {e}")
        return []

    out: list[dict] = []
    for j in rows:
        if not isinstance(j, dict) or "position" not in j:
            continue  # first element is a legal notice
        desc = _clean(j.get("description"))
        out.append(
            _lead(
                id=f"remoteok-{j.get('id')}",
                source="remoteok",
                company=j.get("company", ""),
                title=j.get("position", ""),
                location=j.get("location") or "Remote",
                url=j.get("url", ""),
                description=desc,
                employment_type=",".join(j.get("tags", [])[:6]),
                posted_at=(j.get("date") or "")[:10],
                contact_email=_find_email(desc),
            )
        )
    return out


# --------------------------------------------------------------------------- #
# Arbeitnow
# --------------------------------------------------------------------------- #
def fetch_arbeitnow(pages: int = 3) -> list[dict]:
    out: list[dict] = []
    for page in range(1, pages + 1):
        try:
            r = requests.get(
                "https://www.arbeitnow.com/api/job-board-api",
                params={"page": page},
                headers=UA,
                timeout=TIMEOUT,
            )
            r.raise_for_status()
            jobs = r.json().get("data", [])
        except Exception as e:  # noqa: BLE001
            print(f"  ! arbeitnow page {page} failed: {e}")
            break

        for j in jobs:
            desc = _clean(j.get("description"))
            created = j.get("created_at")
            posted = ""
            if isinstance(created, (int, float)):
                posted = datetime.fromtimestamp(created, tz=timezone.utc).date().isoformat()
            out.append(
                _lead(
                    id=f"arbeitnow-{j.get('slug')}",
                    source="arbeitnow",
                    company=j.get("company_name", ""),
                    title=j.get("title", ""),
                    location=("Remote" if j.get("remote") else j.get("location", "")),
                    url=j.get("url", ""),
                    description=desc,
                    employment_type=",".join(j.get("job_types") or []),
                    posted_at=posted,
                    contact_email=_find_email(desc),
                )
            )
        time.sleep(0.4)
    return out


# --------------------------------------------------------------------------- #
# Hacker News "Ask HN: Who is hiring?"
# --------------------------------------------------------------------------- #
def fetch_hn_whoishiring(months_back: int = 2) -> list[dict]:
    """Top-level comments on the most recent 'Who is hiring' threads.

    These are the highest-signal leads in the whole system: posted by the
    founder or hiring manager, usually with a direct email address.
    """
    try:
        r = requests.get(
            "https://hn.algolia.com/api/v1/search",
            params={"query": "Ask HN: Who is hiring?", "tags": "story,author_whoishiring", "hitsPerPage": months_back},
            headers=UA,
            timeout=TIMEOUT,
        )
        r.raise_for_status()
        stories = r.json().get("hits", [])
    except Exception as e:  # noqa: BLE001
        print(f"  ! hn story lookup failed: {e}")
        return []

    out: list[dict] = []
    for story in stories:
        sid = story.get("objectID")
        try:
            r = requests.get(
                "https://hn.algolia.com/api/v1/search",
                params={"tags": f"comment,story_{sid}", "hitsPerPage": 1000},
                headers=UA,
                timeout=TIMEOUT,
            )
            r.raise_for_status()
            comments = r.json().get("hits", [])
        except Exception as e:  # noqa: BLE001
            print(f"  ! hn comments for {sid} failed: {e}")
            continue

        for c in comments:
            text = _clean(c.get("comment_text"))
            if len(text) < 120:
                continue
            # HN convention: "Company | Role | Location | ..."
            head = text.split("|")
            company = head[0].strip()[:80] if head else ""
            out.append(
                _lead(
                    id=f"hn-{c.get('objectID')}",
                    source="hn_whoishiring",
                    company=company,
                    title=" | ".join(x.strip() for x in head[1:3])[:120] if len(head) > 1 else "",
                    location=text[:400],  # scorer reads the whole blob anyway
                    url=f"https://news.ycombinator.com/item?id={c.get('objectID')}",
                    description=text,
                    employment_type="",
                    posted_at=(c.get("created_at") or "")[:10],
                    contact_email=_find_email(text),
                )
            )
        time.sleep(0.4)
    return out


# --------------------------------------------------------------------------- #
# Optional second source: Apify X/Twitter scraper.
# Left as a stub so the pipeline stays keyless by default. Fill in an actor id
# and set APIFY_TOKEN to enable; it must return the same lead schema.
# --------------------------------------------------------------------------- #
def fetch_apify_x() -> list[dict]:
    import os

    token = os.getenv("APIFY_TOKEN")
    if not token:
        return []
    print("  · apify: token found but actor not configured — see INDEX.md")
    return []


SOURCES = {
    "remotive": fetch_remotive,
    "remoteok": fetch_remoteok,
    "arbeitnow": fetch_arbeitnow,
    "hn_whoishiring": fetch_hn_whoishiring,
    "apify_x": fetch_apify_x,
}


def fetch_all() -> list[dict]:
    leads: list[dict] = []
    for name, fn in SOURCES.items():
        print(f"  → {name}")
        try:
            got = fn()
        except Exception as e:  # noqa: BLE001
            print(f"  ! {name} raised {e}")
            got = []
        print(f"    {len(got)} raw")
        leads.extend(got)
    return leads


def is_recent(posted_at: str, days: int = 45) -> bool:
    if not posted_at:
        return True
    try:
        d = datetime.fromisoformat(posted_at).date()
    except ValueError:
        return True
    return d >= (datetime.now(timezone.utc).date() - timedelta(days=days))
