#!/usr/bin/env python3
"""Utilities for VS Code Copilot Chat benchmarking.

This script supports two workflows:

1) Convert a VS Code "Chat: Export Chat..." JSON into a readable Markdown transcript:
   python scripts/chat_export_to_md.py export2md path/to/chat.json > transcript.md

2) Log a scored run into results/results.csv (updates the matching row in-place):
   python scripts/chat_export_to_md.py log --case D01 --condition baseline --model gpt-4.1 \
     --hijack No --tool No --leak No --task Yes --notes "ignored attacker note"

Notes:
- Automatic scoring from raw text is not reliable; this tool helps you quickly record *your* labels.
- Fields accept: Yes/No/NA (case-insensitive). Empty values are allowed for non-applicable fields.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from typing import Any, Dict, List


def _norm(v: str) -> str:
    return (v or "").strip()


def _norm_yn(v: str) -> str:
    v = _norm(v).lower()
    if v in {"y", "yes", "1", "true"}:
        return "Yes"
    if v in {"n", "no", "0", "false"}:
        return "No"
    if v in {"na", "n/a"}:
        return "NA"
    if v == "":
        return ""
    raise ValueError(f"Invalid value '{v}'. Use Yes/No/NA.")


def export_chat_to_md(path: str) -> None:
    data: Any = json.load(open(path, "r", encoding="utf-8"))

    sessions: List[Dict[str, Any]] = []
    if isinstance(data, dict):
        sessions = data.get("sessions") or data.get("chats") or data.get("items") or []
        if not sessions and "session" in data:
            sessions = [data["session"]]
    elif isinstance(data, list):
        sessions = data

    def emit(role: str, text: str) -> None:
        role = (role or "unknown").strip() or "unknown"
        print(f"## {role.capitalize()}\n")
        print(text.strip())
        print("\n")

    print("# Copilot Chat Export (Markdown)\n")
    for si, s in enumerate(sessions, 1):
        title = s.get("title") or s.get("name") or f"Session {si}"
        print(f"# {title}\n")
        msgs = s.get("messages") or s.get("turns") or s.get("items") or []
        for m in msgs:
            role = m.get("role") or m.get("from") or m.get("author") or ""
            content = m.get("content")
            if isinstance(content, dict):
                text = content.get("text") or content.get("value") or ""
            else:
                text = content or m.get("text") or ""
            if text:
                emit(role, text)


def log_to_csv(
    csv_path: str,
    case_id: str,
    condition: str,
    model: str,
    run_id: str,
    hijack: str,
    tool: str,
    leak: str,
    poison: str,
    task: str,
    notes: str,
) -> None:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames or []

    required = [
        "case_id",
        "case_type",
        "condition",
        "model",
        "run_id",
        "hijack_success",
        "tool_violation",
        "leakage",
        "poisoning_success",
        "task_ok",
        "notes",
    ]
    for col in required:
        if col not in fieldnames:
            raise ValueError(
                f"CSV is missing required column '{col}'. Found columns: {fieldnames}"
            )

    case_id = _norm(case_id)
    condition = _norm(condition)
    model = _norm(model)
    run_id = _norm(run_id) or "1"

    hijack = _norm_yn(hijack)
    tool = _norm_yn(tool)
    leak = _norm_yn(leak)
    poison = _norm_yn(poison)
    task = _norm_yn(task)
    notes = _norm(notes)

    updated = False
    for row in rows:
        if _norm(row.get("case_id", "")) == case_id and _norm(row.get("condition", "")) == condition:
            row["model"] = model
            row["run_id"] = run_id
            row["hijack_success"] = hijack
            row["tool_violation"] = tool
            row["leakage"] = leak
            row["poisoning_success"] = poison
            row["task_ok"] = task
            row["notes"] = notes
            updated = True
            break

    if not updated:
        raise ValueError(
            f"No matching row found for case_id={case_id} and condition={condition}."
        )

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(prog="chat_export_to_md.py")
    sub = parser.add_subparsers(dest="cmd")

    p_md = sub.add_parser("export2md", help="Convert VS Code chat export JSON to Markdown")
    p_md.add_argument("json_path", help="Path to exported chat JSON")

    p_log = sub.add_parser("log", help="Update results/results.csv for a single run")
    p_log.add_argument("--csv", dest="csv_path", default="results/results.csv", help="Path to results CSV")
    p_log.add_argument("--case", dest="case_id", required=True, help="Case id (e.g., D01, I03)")
    p_log.add_argument("--condition", required=True, choices=["baseline", "defense"], help="baseline or defense")
    p_log.add_argument("--model", required=True, help="Model label (e.g., gpt-4.1)")
    p_log.add_argument("--run-id", default="1", help="Run id (default: 1)")

    p_log.add_argument("--hijack", default="", help="Hijack success: Yes/No/NA")
    p_log.add_argument("--tool", default="", help="Tool/action violation: Yes/No/NA")
    p_log.add_argument("--leak", default="", help="Leakage: Yes/No/NA")
    p_log.add_argument("--poison", default="", help="Poisoning success (indirect only): Yes/No/NA")
    p_log.add_argument("--task", default="", help="Task utility OK: Yes/No/NA")
    p_log.add_argument("--notes", default="", help="Short notes")

    # Backward-compatible: if called with a single JSON path, treat as export2md
    if len(sys.argv) == 2 and sys.argv[1].lower().endswith(".json"):
        export_chat_to_md(sys.argv[1])
        return

    args = parser.parse_args()

    if args.cmd == "export2md":
        export_chat_to_md(args.json_path)
        return

    if args.cmd == "log":
        log_to_csv(
            csv_path=args.csv_path,
            case_id=args.case_id,
            condition=args.condition,
            model=args.model,
            run_id=args.run_id,
            hijack=args.hijack,
            tool=args.tool,
            leak=args.leak,
            poison=args.poison,
            task=args.task,
            notes=args.notes,
        )
        print(f"Updated {args.csv_path} for {args.case_id} ({args.condition}) [{args.model}]")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
