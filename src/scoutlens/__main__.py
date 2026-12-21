from __future__ import annotations

import argparse
from pathlib import Path

from .dashboard import render_dashboard
from .loader import load_rounds
from .report import coach_report
from .sample_data import generate_sample_rounds


def main() -> None:
    parser = argparse.ArgumentParser(prog="scoutlens", description=__doc__)
    parser.add_argument("--data", help="GRID-style CSV/JSON export (default: bundled sample data)")
    parser.add_argument("--html", help="Write an HTML dashboard to this path")
    args = parser.parse_args()

    rounds = load_rounds(args.data) if args.data else generate_sample_rounds()
    print(coach_report(rounds))
    if args.html:
        Path(args.html).write_text(render_dashboard(rounds), encoding="utf-8")
        print(f"Dashboard written to {args.html}")


if __name__ == "__main__":
    main()
