from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import llm
from .runbooks import Index, load
from .triage import triage


def evaluate(index: Index, folder: Path) -> dict:
    rows = []
    for case in json.loads((folder / "cases.json").read_text(encoding="utf-8")):
        text = (folder / "logs" / case["log"]).read_text(encoding="utf-8")
        found = triage(text, index)["findings"]
        ranked = [r["id"] for r in found[0]["runbooks"]] if found else []
        want = case["runbook"]
        rows.append({"log": case["log"], "expected": want, "got": ranked[0] if ranked else None,
                     "top1": (ranked[0] if ranked else None) == want,
                     "top3": want in ranked if want else not ranked})
    return {"cases": len(rows), "top1": sum(r["top1"] for r in rows),
            "top3": sum(r["top3"] for r in rows), "rows": rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="devops-assistant")
    parser.add_argument("--runbooks", default="runbooks")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("triage", help="triage a log file, or - for stdin")
    run.add_argument("log")
    run.add_argument("--llm", action="store_true", help="add a citation-checked LLM summary")
    run.add_argument("--json", action="store_true")
    commands.add_parser("eval").add_argument("--folder", default="eval", type=Path)
    args = parser.parse_args(argv)
    try:
        index = Index(load(args.runbooks))
        if args.command == "eval":
            print(json.dumps(evaluate(index, args.folder), indent=2))
            return 0
        text = sys.stdin.read() if args.log == "-" else Path(args.log).read_text("utf-8", "replace")
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    result = triage(text, index, complete=llm.complete if args.llm else None)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    if not result["findings"]:
        print("No warnings or errors found.")
    for f in result["findings"]:
        print(f"[{f['id']}] severity {f['severity']}, {f['count']}x, lines {f['lines']}\n    {f['example']}")
        print("    runbook: " + (", ".join(f"{r['id']} ({r['score']})" for r in f["runbooks"]) or "no match"))
    if result["summary"]:
        print("\n" + result["summary"])
    if result["summary_rejected"]:
        print("\nLLM summary withheld: " + "; ".join(result["summary_rejected"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
