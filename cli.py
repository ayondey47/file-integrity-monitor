"""Command-line interface for the file integrity monitor.

Usage:
    python cli.py baseline ./myproject -o baseline.json
    python cli.py check ./myproject -b baseline.json
"""

from __future__ import annotations

import argparse
import json

from integritymonitor import build_baseline, compare, ChangeReport


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Detect added/removed/modified files via SHA-256 baselines."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_base = sub.add_parser("baseline", help="Record a baseline of file hashes")
    p_base.add_argument("directory")
    p_base.add_argument("-o", "--output", default="baseline.json")

    p_check = sub.add_parser("check", help="Compare a directory against a baseline")
    p_check.add_argument("directory")
    p_check.add_argument("-b", "--baseline", default="baseline.json")

    args = parser.parse_args(argv)

    if args.command == "baseline":
        baseline = build_baseline(args.directory)
        with open(args.output, "w", encoding="utf-8") as fh:
            json.dump(baseline, fh, indent=2, sort_keys=True)
        print(f"Baseline of {len(baseline)} files written to {args.output}")
        return 0

    # check
    try:
        with open(args.baseline, encoding="utf-8") as fh:
            baseline = json.load(fh)
    except FileNotFoundError:
        print(f"Baseline not found: {args.baseline}")
        return 2

    report: ChangeReport = compare(baseline, build_baseline(args.directory))
    print(report.summary())
    return 0 if report.clean else 1


if __name__ == "__main__":
    raise SystemExit(main())
