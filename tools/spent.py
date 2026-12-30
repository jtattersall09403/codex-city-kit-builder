#!/usr/bin/env python3
"""What this lane has cost so far, at list price, against what it may spend: this session, and those before it (before.json).

    python tools/spent.py <lane>            prints it, and writes docs/identities/<lane>/spent.json for the lead to add up
    python tools/spent.py                   every lane's last figure

It reads the session's own transcripts, its subagents' among them. The lanes' shares are docs/identities/budget.json. At
`wrap` stop starting new pieces and finish what stands; at `most` push, hand over and end. Exit 3 from `wrap` on.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys
import time

# List prices from the claude-api skill's model table (read 2026-12-16); claude-opus-5-6 from
# https://platform.claude.com/docs/en/models/opus-5-6/overview (read 2026-12-23); claude-sonnet-5-6 from
# https://platform.claude.com/docs/en/about-claude/pricing (read 2026-12-23: "Claude Sonnet 5.6 | $2 / MTok | $2.50 / MTok |
# $4 / MTok | $0.10 / MTok | $10 / MTok", the columns input, 5m write, 1h write, cache hits, output).
PRICES = {"claude-fable-5-1": (10.0, 50.0, 0.25), "claude-opus-5-5": (4.0, 20.0, 0.20),
          "claude-opus-5-6": (4.0, 20.0, 0.20),
          "claude-fable-5-2": (8.0, 40.0, 0.20),
          "claude-sonnet-5-6": (2.0, 10.0, 0.10), "claude-sonnet-5-5": (2.0, 10.0, 0.10),
          "claude-haiku-5-5": (0.10, 0.50, 0.01)}
# Claude Code stores an agent's context in the one-hour cache (usage.cache_creation.ephemeral_1h_input_tokens), whose
# write is priced at 2x input (the five-minute cache's would be 1.25x). STORE_1H prices one rebuild of a stored context.
WRITE = 2.0
STORE_1H = 2.0


def project_dir(root=None):
    root = root or os.getcwd()
    cfg = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", root))


def usage_by_model(directory, days=7, now=None):
    """{model: {input, output, cache_read, cache_write}} over every transcript touched in the last `days`."""
    cutoff = (now or time.time()) - days * 86400
    out = collections.defaultdict(lambda: collections.Counter())
    for path in glob.glob(os.path.join(directory, "**", "*.jsonl"), recursive=True):
        if os.path.getmtime(path) < cutoff:
            continue
        calls = {}  # one model call spans several records; the last carries the final usage
        for n, line in enumerate(open(path, errors="replace")):
            if '"usage"' not in line:
                continue
            try:
                m = json.loads(line).get("message") or {}
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("usage") and m.get("model") != "<synthetic>":
                calls[m.get("id") or f"{path}:{n}"] = (m.get("model") or "unknown", m["usage"])
        for model, u in calls.values():
            c = out[model]
            c["input"] += u.get("input_tokens") or 0
            c["output"] += u.get("output_tokens") or 0
            c["cache_read"] += u.get("cache_read_input_tokens") or 0
            c["cache_write"] += u.get("cache_creation_input_tokens") or 0
    return out


def usd(model, c):
    """Dollars for a model's counters, None when the model has no price."""
    p = PRICES.get(model)
    if not p:
        return None
    return (c["input"] * p[0] + c["cache_write"] * p[0] * WRITE + c["output"] * p[1] + c["cache_read"] * p[2]) / 1e6


def total(by_model):
    return sum(usd(m, c) or 0 for m, c in by_model.items())


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    base = os.path.join(ROOT, "docs/identities")
    share = json.load(open(os.path.join(base, "budget.json")))["lanes"]
    if not argv:
        for lane in share:
            f = os.path.join(base, lane, "spent.json")
            print(f"{lane:20}", json.load(open(f)) if os.path.exists(f) else "nothing written yet")
        return 0
    lane = argv[0]
    cfg = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    by = usage_by_model(os.path.join(cfg, "projects"), 7)
    if not by:
        print(f"NO TRANSCRIPT under {cfg}/projects: say so in your work log and count your turns instead")
        return 2
    odd = [m for m in by if m not in PRICES]
    old = os.path.join(base, lane, "before.json")  # what the lane's earlier sessions cost: {"usd": dollars}
    d, at = round(total(by) + (json.load(open(old))["usd"] if os.path.exists(old) else 0), 2), share[lane]
    os.makedirs(os.path.join(base, lane), exist_ok=True)
    json.dump({"usd": d, "at": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "unpriced": odd}, open(os.path.join(base, lane, "spent.json"), "w"))
    print(f"{lane}: {d:.2f} dollars of {at['most']}; wrap up from {at['wrap']}." + (f" No price for {odd}." if odd else ""))
    if d >= at["most"]:
        print("STOP: push, hand over and end now.")
    elif d >= at["wrap"]:
        print("WRAP UP: begin nothing new. Finish what stands, hand over, end.")
    return 3 if d >= at["wrap"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
