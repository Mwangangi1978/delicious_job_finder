"""Module 02 entry point: fetch → dedupe → filter → score → write leads.json"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import score as scoring
import sources

DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)

# A lead has to at least look like it belongs in the GTM/technical world before
# we spend a score on it. Cheap prefilter, deliberately loose.
RELEVANT = re.compile(
    r"(gtm|go[- ]to[- ]market|growth|forward[- ]deployed|solutions?\s*eng|"
    r"sales\s*eng|automation|revenue|lifecycle|marketing\s*(ops|eng)|"
    r"customer\s*success|technical\s*support|deliverability|founding\s*eng|"
    r"integration|implementation|demand\s*gen|outbound)",
    re.I,
)


def dedupe(leads: list[dict]) -> list[dict]:
    seen: set[tuple[str, str]] = set()
    out: list[dict] = []
    for lead in leads:
        key = (
            (lead.get("company") or "").strip().lower(),
            (lead.get("title") or "").strip().lower(),
        )
        if key in seen and key != ("", ""):
            continue
        seen.add(key)
        out.append(lead)
    return out


def main(min_score: int = 40, limit: int = 60) -> list[dict]:
    print("Fetching leads…")
    raw = sources.fetch_all()
    print(f"\n{len(raw)} raw leads")

    leads = dedupe(raw)
    print(f"{len(leads)} after dedupe")

    leads = [
        l for l in leads
        if RELEVANT.search(f"{l.get('title','')} {l.get('description','')[:600]}")
        and sources.is_recent(l.get("posted_at", ""))
    ]
    print(f"{len(leads)} after relevance + recency prefilter")

    leads = scoring.score_all(leads)
    kept = [l for l in leads if l["iep_score"] >= min_score][:limit]

    (DATA / "leads.json").write_text(json.dumps(kept, indent=2))

    with (DATA / "leads.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["score", "bucket", "company", "title", "location", "source", "email", "url"])
        for l in kept:
            w.writerow([
                l["iep_score"], l["bucket"], l.get("company", ""), l.get("title", ""),
                (l.get("location", "") or "")[:60], l.get("source", ""),
                l.get("contact_email") or "", l.get("url", ""),
            ])

    buckets = {b: sum(1 for l in kept if l["bucket"] == b) for b in ("apply", "review", "archive")}
    print(f"\n{len(kept)} leads scored >= {min_score}  →  data/leads.json")
    print(f"  apply: {buckets['apply']}   review: {buckets['review']}")
    print("\nTop 10:")
    for l in kept[:10]:
        mail = f"  ✉ {l['contact_email']}" if l.get("contact_email") else ""
        print(f"  {l['iep_score']:3d}  {l.get('company','?')[:28]:28s}  {l.get('title','?')[:44]}{mail}")

    return kept


if __name__ == "__main__":
    main()
