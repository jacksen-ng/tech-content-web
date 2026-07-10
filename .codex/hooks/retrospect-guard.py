#!/usr/bin/env python3
"""Stop hook: block session end while the retrospect queue is non-empty.

harness-engineering Phases 6/7 append failure lines to .claude/state/retrospect-queue.md;
Phase 9 writes the lessons and clears it. A non-empty queue at Stop means lessons were never
written — block once and point at them. Honors stop_hook_active so it can never loop.
"""
import json, os, sys

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    if data.get("stop_hook_active"):
        sys.exit(0)
    queue = os.path.join(os.environ.get("CLAUDE_PROJECT_DIR", "."),
                         ".claude", "state", "retrospect-queue.md")
    try:
        with open(queue) as f:
            pending = [l.strip() for l in f if l.strip()]
    except FileNotFoundError:
        sys.exit(0)
    if not pending:
        sys.exit(0)
    print(json.dumps({
        "decision": "block",
        "reason": ("Retrospect pending — run harness-engineering Phase 9 before stopping. "
                   "Unprocessed failures:\n"
                   + "\n".join(f"  - {l}" for l in pending[:10])
                   + "\nWrite/update LESSONS.md entries, then clear "
                     ".claude/state/retrospect-queue.md."),
    }))

if __name__ == "__main__":
    main()
