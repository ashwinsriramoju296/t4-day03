"""CLI for the Day 3 Track 4 simulated deployments."""
from __future__ import annotations

import argparse
import json
import os

from . import boutiqueflow, depositdesk, mroledger
from .store import DecisionStore

MODULES = {"depositdesk": depositdesk, "mroledger": mroledger, "boutiqueflow": boutiqueflow}


def _load(value: str):
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8") as handle:
            return json.load(handle)
    if os.path.exists(value):
        with open(value, encoding="utf-8") as handle:
            return json.load(handle)
    return json.loads(value)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="t4d3.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in MODULES:
        node = sub.add_parser(name)
        if name == "depositdesk":
            node.add_argument("--data", required=True)
            node.add_argument("--record", required=True)
        elif name == "mroledger":
            node.add_argument("--data", required=True)
            node.add_argument("--record", required=True)
        else:
            node.add_argument("--record", required=True)
        node.add_argument("--store", default="data/decisions.json")
    roi = sub.add_parser("roi")
    roi.add_argument("product", choices=tuple(MODULES))
    roi.add_argument("--assumptions", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "roi":
            result = MODULES[args.product].compute_roi(_load(args.assumptions))
        else:
            mod = MODULES[args.command]
            payload = _load(args.record)
            if args.command == "depositdesk":
                result = mod.DepositDeskModel.from_csv(args.data).decide(payload)
            elif args.command == "mroledger":
                result = mod.MroLedgerModel.from_csv(args.data).decide(payload)
            else:
                result = mod.decide(payload)
            DecisionStore(args.store).append(result)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0
