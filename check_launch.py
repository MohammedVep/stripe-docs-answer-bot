"""Ask the launch questions, score every answer and check its Langfuse trace.

python check_launch.py              ask all questions, about 9 minutes
python check_launch.py Q02 R03      ask only these

Reads launch_questions.csv. Saves every reply in evidence/launch-check.md on a full run.
Exits 1 if a launch question is not correct, used an older source or has no trace.
Needs Ollama, and Langfuse with its keys in .env.
"""

import base64
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

import tracing
from bot import MODEL, BotError, Chat
from library import ROOT

QUESTIONS = ROOT / "launch_questions.csv"
REPORT = ROOT / "evidence" / "launch-check.md"
SIZES = {"launch": 20, "reworded": 10, "held-out": 10}


def load_questions():
    with QUESTIONS.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for name, size in SIZES.items():
        ids = {row["question_id"] for row in rows if row["set"] == name}
        if len(ids) != size:
            sys.exit(f"Expected {size} {name} questions, found {len(ids)}")
    return rows


def missing_items(reply, must_include):
    """Return the required items a reply lacks. Items are split by ; and are regexes."""
    text = reply.split("\n\nSource: ")[0].replace('"', "'")  # the citation can't earn a mark
    text = re.sub(r"\s*=\s*", "=", text)
    return [item for item in must_include.split(";") if not re.search(item, text, re.I)]


def fetch_steps(trace_id):
    """Read a trace back from Langfuse. Return [] if it never arrives."""
    keys = f"{os.environ['LANGFUSE_PUBLIC_KEY']}:{os.environ['LANGFUSE_SECRET_KEY']}"
    query = urllib.parse.urlencode({"traceId": trace_id, "fields": "core,basic,io,metadata", "limit": 100})
    request = urllib.request.Request(
        f"{os.environ['LANGFUSE_BASE_URL']}/api/public/v2/observations?{query}",
        headers={"Authorization": "Basic " + base64.b64encode(keys.encode()).decode()},
    )
    for _ in range(10):
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                steps = json.load(response)["data"]
        except OSError:
            steps = []
        if any(step["name"] == "stripe-docs-bot" for step in steps):
            return steps
        time.sleep(2)
    return []


def value(data):
    """Langfuse returns some fields as JSON text."""
    try:
        return json.loads(data) if isinstance(data, str) else data
    except json.JSONDecodeError:
        return data


def check_trace(trace_id):
    """Return (traced, outdated, source) from what Langfuse stored."""
    steps = fetch_steps(trace_id) if trace_id else []
    root = next((s for s in steps if s["name"] == "stripe-docs-bot"), None)
    logged = (value(root.get("metadata")) or {}) if root else {}
    page, status = logged.get("source_page"), logged.get("source_status")
    searched = [hit["status"] for s in steps if s["name"] == "search-docs" for hit in value(s["output"]) or []]
    return bool(page and status), "older" in [status, *searched], page or "unknown"


def main():
    rows = load_questions()
    wanted = sys.argv[1:]
    unknown = set(wanted) - {row["question_id"] for row in rows}
    if unknown:
        sys.exit(f"No such question: {', '.join(sorted(unknown))}")
    rows = [row for row in rows if not wanted or row["question_id"] in wanted]
    if tracing.client is None:
        print("Tracing is off, so no question will count as traced.")

    for row in rows:
        try:
            chat = Chat()  # a new conversation, so no question affects the next
            row["reply"] = chat.reply(row["question"])
            row["trace"] = (chat.trace_url or "").rsplit("/", 1)[-1]
        except BotError as error:  # keep the row, so no question is dropped
            row["reply"], row["trace"] = f"ERROR: {error}", ""
        row["missing"] = missing_items(row["reply"], row["must_include"])
        print(f"{'PASS' if not row['missing'] else 'FAIL'}  {row['question_id']}  {row['question']}"
              + (f"  missing: {', '.join(row['missing'])}" if row["missing"] else ""), flush=True)
    tracing.flush()
    for row in rows:
        row["traced"], row["outdated"], row["source"] = check_trace(row["trace"])

    totals, ok = [], True
    for name in SIZES:
        group = [row for row in rows if row["set"] == name]
        if group:
            correct = sum(not row["missing"] and not row["outdated"] for row in group)
            outdated, traced = (sum(row[key] for row in group) for key in ("outdated", "traced"))
            totals.append(f"{name}: correct {correct}/{len(group)}, outdated {outdated}/{len(group)}, "
                          f"traced {traced}/{len(group)}")
            if name == "launch":
                ok = correct == traced == len(group) and not outdated
    print("\n" + "\n".join(totals))

    if not wanted:
        lines = ["# Launch check", "", f"Written by `check_launch.py` on {time.strftime('%Y-%m-%d')}, "
                 f"using `{MODEL}`.", "", *(f"- {total}" for total in totals), "",
                 "| # | correct | outdated | traced | source | missing | trace |", "|---|---|---|---|---|---|---|"]
        for row in rows:
            marks = ["yes" if mark else "no" for mark in
                     (not row["missing"] and not row["outdated"], row["outdated"], row["traced"])]
            missing = ", ".join(f"`{item}`" for item in row["missing"]).replace("|", "\\|")
            lines.append(f"| {row['question_id']} | {' | '.join(marks)} | {row['source']} | {missing} "
                         f"| `{row['trace'][:8]}` |")
        for row in rows:
            lines += ["", f"## {row['question_id']}. {row['question']}", "", row["reply"]]
        REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Saved every reply in {REPORT.relative_to(ROOT)}")
    sys.exit(not ok)


if __name__ == "__main__":
    main()
