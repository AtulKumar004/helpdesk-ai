"""PreToolUse hook: block shell commands that reference .env secret files.

Permission deny rules (Read/Edit) only cover Claude's file tools. A shell
command like `cat .env` or `. ./.env` bypasses them, so this hook inspects
Bash/PowerShell commands and denies any that name a .env file.
`.env.example` is allowed since it holds no secrets.
"""

import json
import re
import sys

# `.env` or `.env.<suffix>` as a standalone path segment (not `.envrc`, `dotenv`, `.venv`).
ENV_FILE = re.compile(r"(?:^|[^\w.])\.env(?:\.([\w-]+))?(?![\w.-])")


def references_env_file(command: str) -> bool:
    return any(m.group(1) != "example" for m in ENV_FILE.finditer(command))


def main() -> None:
    payload = json.load(sys.stdin)
    command = payload.get("tool_input", {}).get("command") or ""
    if references_env_file(command):
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            "Blocked by project rule: Claude must never access .env files. "
                            "Ask the user to run this command themselves if needed."
                        ),
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
