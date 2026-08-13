"""Offline test for the AI-register filter. No network, no API key.

Run: python test_banned.py
"""

from generate import banned_hits

CLEAN = (
    "Tison.io took six early-stage startups from zero GTM infrastructure to a "
    "working pipeline, across three continents. That is the closest thing I have "
    "to being your first GTM hire. Your posting says you want someone who "
    "automates their own job — the $120K in tuition revenue at Baret came out of "
    "a sequencing and scoring setup I built, not a list someone handed me."
)

SLOP = (
    "I am writing to express my interest in this role. I am excited to apply and "
    "passionate about leveraging robust, seamless solutions to spearhead synergy "
    "in today's dynamic landscape. It's not just a job."
)


def main() -> int:
    clean = banned_hits(CLEAN)
    slop = banned_hits(SLOP)

    print(f"clean sample : {len(clean)} hits {clean}")
    print(f"slop sample  : {len(slop)} hits {slop}")

    ok = not clean and len(slop) >= 7
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
