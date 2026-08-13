"""Offline tests for the IEP rubric. No network. Run: python test_score.py

Calibrated against the two worked examples in
`01_source_of_truth/examples/`, so the rubric is checked against real postings
rather than only synthetic ones.
"""

import score as scoring

SILIXON = {
    "title": "Junior Growth Engineer",
    "company": "siliXon",
    "location": "London based, Full-time",
    "employment_type": "full_time",
    "posted_at": "",
    "description": (
        "Fresh off our $1.5M raise, siliXon is hiring a full-stack engineer as the first "
        "person to join our team of two co-founders. Ship growth experiments end-to-end: "
        "landing pages, signup flows, referral mechanics, lifecycle emails. Funnel "
        "instrumentation and event tracking (PostHog or similar). React + TypeScript. "
        "Python for scripts, automations, and lightweight APIs (FastAPI a plus). PostgreSQL. "
        "Webhooks and third-party API integrations (Stripe, Resend/SendGrid, Slack, Discord, "
        "Intercom). Workflow automation tools like n8n or Zapier. Using frontier model SDKs "
        "(Anthropic, OpenAI) to automate content. Comfort with MCPs and agent frameworks "
        "(LangGraph, LangChain). Supabase (Auth, Storage). Email me at mihai@silixon.io"
    ),
    "contact_email": "mihai@silixon.io",
}

PEEKER = {
    "title": "Technical QA & Inbox Support Specialist",
    "company": "Peeker",
    "location": "Full-time, remote",
    "employment_type": "full_time",
    "posted_at": "",
    "description": (
        "Peeker is a cold email infrastructure and deliverability platform. Manually QA the "
        "inbox uploader and connection flows across Smartlead, Instantly, EmailBison, and "
        "PlusVibe. A background in cold email, cold email infrastructure, and/or GTM. You use "
        "AI tools (Claude, Cursor, coding assistants) the way a developer does, to write "
        "scripts, query APIs, build reports. Automations experience: building workflows in "
        "tools like Make, n8n, or Zapier. Email conrad@peeker.ai"
    ),
    "contact_email": "conrad@peeker.ai",
}

US_ONLY = {
    "title": "Growth Engineer",
    "company": "SomeCo",
    "location": "Remote - US only",
    "employment_type": "full_time",
    "posted_at": "",
    "description": (
        "Remote US only. Must be authorized to work in the United States. Python, React, "
        "PostHog, HubSpot. 5+ years of experience required."
    ),
    "contact_email": None,
}

IDEAL = {
    "title": "GTM Engineer",
    "company": "DreamCo",
    "location": "Remote - Worldwide",
    "employment_type": "full_time",
    "posted_at": "",
    "description": (
        "We just raised our seed round and are making our first GTM hire. Fully remote, we "
        "hire globally. You'll build automations against HubSpot, Clay, and Instantly, "
        "instrument the funnel in PostHog, and use the Anthropic SDK and MCP to automate "
        "outbound. Python and TypeScript. Email founder@dreamco.com"
    ),
    "contact_email": "founder@dreamco.com",
}

NOT_TECHNICAL = {
    "title": "Growth Marketing Manager",
    "company": "AdCo",
    "location": "Remote - Worldwide",
    "employment_type": "full_time",
    "posted_at": "",
    "description": "Own our brand voice, run paid social, manage agencies and creative reviews.",
    "contact_email": None,
}


def check(name, lead, expect_bucket, expect_min=None, expect_max=None):
    s, why = scoring.score_lead(lead)
    b = scoring.bucket(s)
    ok = b == expect_bucket
    if expect_min is not None:
        ok = ok and s >= expect_min
    if expect_max is not None:
        ok = ok and s <= expect_max
    print(f"{'PASS' if ok else 'FAIL'}  {name:22s} score={s:3d} bucket={b:8s} (expected {expect_bucket})")
    for w in why:
        print(f"        · {w}")
    print()
    return ok


if __name__ == "__main__":
    results = [
        # Perfect on paper, killed by "London based" — the whole point of the rubric.
        check("siliXon (on-site)", SILIXON, "archive", expect_max=39),
        # Remote + GTM ecosystem + named contact, adjacent title → review/apply.
        check("Peeker (remote)", PEEKER, "apply", expect_min=55, expect_max=80),
        # Right title, wrong geography.
        check("US-only growth eng", US_ONLY, "archive", expect_max=39),
        # The shape we are hunting.
        check("ideal remote GTM", IDEAL, "apply", expect_min=80),
        # Growth in the title but no code anywhere.
        check("non-technical growth", NOT_TECHNICAL, "archive", expect_max=39),
    ]
    print(f"{sum(results)}/{len(results)} passed")
    raise SystemExit(0 if all(results) else 1)
