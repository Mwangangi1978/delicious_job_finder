#!/usr/bin/env python3
"""Orchestrator.

    python run.py leads          # 02 — fetch and score
    python run.py outputs        # 03 — generate application packs
    python run.py outbound       # 04 — dry-run delivery
    python run.py outbound --send
    python run.py all
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def run_leads() -> None:
    sys.path.insert(0, str(ROOT / "02_leadgen"))
    import run as leadgen_run  # type: ignore

    leadgen_run.main()


def run_outputs() -> None:
    sys.path.insert(0, str(ROOT / "03_outputs"))
    import generate  # type: ignore

    generate.main()


def run_outbound(send: bool) -> None:
    sys.path.insert(0, str(ROOT / "04_outbound"))
    import send as sender  # type: ignore

    sender.main(send=send)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(1)

    step = sys.argv[1]
    send = "--send" in sys.argv

    if step in ("leads", "all"):
        print("\n=== 02 leadgen ===")
        run_leads()
    if step in ("outputs", "all"):
        print("\n=== 03 outputs ===")
        run_outputs()
    if step in ("outbound", "all"):
        print("\n=== 04 outbound ===")
        run_outbound(send=send)
    if step not in ("leads", "outputs", "outbound", "all"):
        print(__doc__)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
