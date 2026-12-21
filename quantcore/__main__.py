"""Command line: freeze public data, check it, run the pre-declared studies.

    python -m quantcore fetch --end 2026-12-19
    python -m quantcore check
    python -m quantcore study trend cross funding carry

Research only. No credentials, no account access, no order routes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import data, registry, study


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="quantcore", description=__doc__.splitlines()[0])
    parser.add_argument("--data", default="data/quantcore/bybit-2026-12-19", help="snapshot folder")
    parser.add_argument("--out", default="results/quantcore", help="report folder")
    sub = parser.add_subparsers(dest="command", required=True)
    fetch = sub.add_parser("fetch", help="download a frozen public snapshot")
    fetch.add_argument("--end", required=True, help="first UTC day not included")
    sub.add_parser("check", help="verify the manifest and summarise data problems")
    run = sub.add_parser("study", help="run pre-declared families on development bars")
    run.add_argument("families", nargs="+", choices=list(study.FAMILIES))
    run.add_argument("--capital", type=float, default=500.0)
    sub.add_parser("combine", help="correlate and blend the primary rules")
    args = parser.parse_args(argv)
    root, out = Path(args.data), Path(args.out)

    if args.command == "fetch":
        data.download(root, args.end, spot=("BTCUSDT", "ETHUSDT"))
        print("dataset", data.verify(root))
    elif args.command == "check":
        panel = data.load(root)
        report = data.validate(panel)
        out.mkdir(parents=True, exist_ok=True)
        (out / "data_quality.json").write_text(json.dumps(report, indent=1))
        listed = [v for v in report.values() if v.get("bars")]
        print("dataset", panel.dataset)
        print(f"{len(listed)} symbols, {panel.index[0].date()} to {panel.index[-1].date()}")
        for key in ("gaps", "bad_ohlc", "zero_turnover", "jumps_over_50pct"):
            print(f"  {key}: {sum(v[key] for v in listed)} bars in {sum(v[key] > 0 for v in listed)} symbols")
        print(f"  ended contracts: {sum(v['ended'] for v in listed)}; with funding history: {sum(v['funding'] for v in listed)}")
    elif args.command == "study":
        panel = registry.sealed(data.load(root))
        print(f"development bars to {panel.index[-1].date()}; hold-out from {registry.HOLDOUT.date()} stays sealed")
        for family in args.families:
            print(family)
            report = study.study(panel, family, args.capital, out)
            print(f"  stage reached: {report['stage_reached']}")
    else:
        print(json.dumps(study.combine(out), indent=1))


if __name__ == "__main__":
    main()
