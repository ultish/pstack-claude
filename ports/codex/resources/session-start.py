#!/usr/bin/env python3
"""Return Codex SessionStart routing instructions for pstack."""

import json
import os
from pathlib import Path


def main():
    if os.environ.get("PSTACK_DISABLE_SESSION_HOOK") == "1":
        return
    default = Path(__file__).with_name("session-start.md")
    override = Path(os.environ.get("PSTACK_SESSION_HOOK_FILE", ""))
    context = default.read_text(encoding="utf-8")
    if override.is_absolute():
        try:
            context = override.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            pass
    if os.environ.get("PSTACK_ENABLE_ARENA") != "1":
        context += "\nUse the standalone arena skill only on an explicit request. Interrogate and Eval can run their own review or trial lanes."
    if os.environ.get("PSTACK_DISABLE_WORKTREES") == "1":
        context += "\nWork in the current checkout and branch unless the user requests a worktree. Use separate writable paths for independent work or run it in sequence."
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "SessionStart", "additionalContext": context,
    }}))


if __name__ == "__main__":
    main()
