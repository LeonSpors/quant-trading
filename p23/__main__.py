import argparse
import json
from pathlib import Path
from .data import check_root, fetch, ingest, TOTAL
from .engine import replay
from .paper import paper
from .dashboard import dashboard
from .verify import verify


def main():
    commands = dict(
        fetch=fetch,
        ingest=ingest,
        replay=replay,
        verify=verify,
        dashboard=dashboard,
        paper=paper,
    )
    parser = argparse.ArgumentParser(
        description="Local archive controls. Only fetch uses the network."
    )
    parser.add_argument("command", choices=commands)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--days", type=int, required=True)
    args = parser.parse_args()
    if not 1 <= args.days <= TOTAL:
        parser.error(f"--days must be in 1..{TOTAL}")
    result = commands[args.command](check_root(args.root), args.days)
    if result:
        print(json.dumps(result, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
