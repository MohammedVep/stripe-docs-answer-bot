"""Ask the bot real questions and save their Langfuse traces in evidence/.

Needs Ollama, a running Langfuse and its keys in .env. Everything saved here is
copied from Langfuse, not from the bot, so it shows what was really recorded.
"""

import base64
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import tracing
from bot import MODEL, Chat
from library import ROOT

# Each list is one conversation.
CONVERSATIONS = [
    ["How do I take payments from my customers online orders?", "continue"],
    ["how do I charge a customer's saved card when they come back to buy again?"],
    ["how do I take the payment now but only capture it when the order ships?"],
    ["how do I refund part of a payment in Node.js?"],
    ["how do I pay out sellers with Stripe Connect?"],
    ["what is the weather in Paris?"],
]
FIELDS = "core,basic,io,metadata,model,usage,metrics"


def fetch(trace_id):
    """Read a trace's steps back from Langfuse, waiting until its root step is stored."""
    host = os.environ["LANGFUSE_BASE_URL"]
    keys = f"{os.environ['LANGFUSE_PUBLIC_KEY']}:{os.environ['LANGFUSE_SECRET_KEY']}"
    query = urllib.parse.urlencode({"traceId": trace_id, "fields": FIELDS, "limit": 100})
    request = urllib.request.Request(
        f"{host}/api/public/v2/observations?{query}",
        headers={"Authorization": "Basic " + base64.b64encode(keys.encode()).decode()},
    )
    for _ in range(30):
        with urllib.request.urlopen(request, timeout=30) as response:
            steps = json.load(response)["data"]
        if any(step["name"] == "stripe-docs-bot" for step in steps):
            return sorted(steps, key=lambda step: (step["name"] != "stripe-docs-bot", step["startTime"]))
        time.sleep(2)
    sys.exit(f"Trace {trace_id} never reached Langfuse")


def value(data):
    """Langfuse returns some fields as JSON text."""
    try:
        return json.loads(data) if isinstance(data, str) else data
    except json.JSONDecodeError:
        return data


def tidy(step):
    kept = {key: value(step.get(key)) for key in ("name", "type", "startTime", "latency", "input", "output")}
    kept["latency"] = kept["latency"] or 0  # Langfuse leaves instant steps blank
    if step["type"] == "GENERATION":
        kept.update(model=step.get("providedModelName"), tokens=step.get("usageDetails"))
    if step["name"] == "stripe-docs-bot":
        logged = value(step.get("metadata")) or {}
        kept["metadata"] = {k: value(v) for k, v in logged.items() if k.startswith("source_")}
    return kept


if tracing.client is None:
    sys.exit("Tracing is off. Add the Langfuse keys to .env first.")
ids = []
for messages in CONVERSATIONS:
    chat = Chat()
    for message in messages:
        chat.reply(message)
        ids.append(chat.trace_url.rsplit("/", 1)[1])
        print(f"{chat.source or 'no source':<45} {message}")
tracing.flush()

traces = [{"trace_id": trace_id, "steps": [tidy(s) for s in fetch(trace_id)]} for trace_id in ids]
folder = ROOT / "evidence"
folder.mkdir(exist_ok=True)
(folder / "traces.json").write_text(json.dumps(traces, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

rows, details = [], []
for number, trace in enumerate(traces, 1):
    root = next(s for s in trace["steps"] if s["name"] == "stripe-docs-bot")
    logged = root["metadata"]
    source = logged["source_page"]
    link = "none" if source == "none" else f"[`{source}`]({logged['source_url']})"
    rows.append(f"| {number} | {root['input']} | {link} | {logged['source_status']} "
                f"| {root['latency']:.1f}s | `{trace['trace_id'][:8]}` |")
    details.append(f"## {number}. {root['input']}\n\nTrace `{trace['trace_id']}`, {root['startTime']}\n")
    details.append("| step | seconds | tokens in / out |\n|---|---|---|")
    for step in trace["steps"]:
        if step is not root:
            tokens = step.get("tokens") or {}
            used = f"{tokens['input']} / {tokens['output']}" if tokens else ""
            details.append(f"| {step['name']} | {step['latency']:.1f} | {used} |")
    for step in trace["steps"]:
        if step["name"] == "review-pages":
            details.append("\nPages reviewed:\n\n| page | verdict | reason |\n|---|---|---|")
            for review in value(step["output"])["reviews"]:
                reason = review["reason"].replace("|", "\\|")
                details.append(f"| `{review['page']}` | {review['verdict']} | {reason} |")
    details.append(f"\n<details><summary>Answer</summary>\n\n{root['output']}\n\n</details>\n")

(folder / "README.md").write_text("\n".join([
    "# Langfuse evidence", "",
    f"Real questions put to the bot on {traces[0]['steps'][0]['startTime'][:10]}, using `{MODEL}`. "
    "The figures below were read back from Langfuse. `traces.json` has the full record, "
    "including every prompt and model reply.", "",
    "Langfuse runs on a private machine, so the trace IDs can't be opened from here. "
    "To record a new set, run `python export_evidence.py`.", "",
    "| # | question | source logged | status | time | trace |", "|---|---|---|---|---|---|",
    *rows, "", *details,
]), encoding="utf-8")
print(f"Saved {len(traces)} traces in {folder.name}/")
