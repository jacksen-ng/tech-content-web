#!/usr/bin/env python3
"""PreToolUse hook: gate package-install commands (slopsquatting / supply-chain guard).

Reads the PreToolUse JSON on stdin. If the Bash command is a package install
(npm/pnpm/yarn/bun/pip/uv/poetry/npx…), returns an "ask" decision with a verify-first
reminder. Anything else passes through silently (exit 0, no output = defer to normal flow).
"""
import json, re, sys

INSTALL_PATTERNS = [
    r"\bnpm\s+(install|i|add)\b", r"\bpnpm\s+(install|add|i|dlx)\b",
    r"\byarn\s+add\b", r"\bbun\s+(install|add|a)\b", r"\bbunx\b",
    r"\bpip3?\s+install\b", r"\buv\s+(add|pip\s+install)\b",
    r"\bpoetry\s+add\b", r"\bnpx\s+\S", r"\bpnpm\s+dlx\b",
]
REASON = (
    "[supply-chain] Package-install command detected. Before approving, ground each NEW package "
    "against the live registry (slopsquatting guard):\n"
    "  - Exists?  npm view <pkg>  /  curl -fsS https://pypi.org/pypi/<pkg>/json  (404 = hallucination, do NOT install)\n"
    "  - Official, not a 1-2 char look-alike of a popular package?\n"
    "  - Sane signals: real source repo, named maintainers, age, non-trivial downloads?\n"
    "  - Prefer non-executing: npm --ignore-scripts / pip --only-binary=:all:"
)

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    if data.get("tool_name") != "Bash":
        sys.exit(0)
    cmd = (data.get("tool_input") or {}).get("command", "") or ""
    if not any(re.search(p, cmd) for p in INSTALL_PATTERNS):
        sys.exit(0)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": REASON,
    }}))

if __name__ == "__main__":
    main()
