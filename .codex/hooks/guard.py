"""
A Codex hook. Codex runs this script at two moments:

  SessionStart  -> we print a short reminder that becomes context for Codex.
  PreToolUse    -> before Codex runs a shell command or edits a file, we read
                   what it is about to do. Exit code 2 blocks the action and
                   the message on stderr is shown to Codex as the reason.

Hooks are plain programs. This one uses only the Python standard library.
"""

import json
import re
import sys

event = json.load(sys.stdin)
name = event.get("hook_event_name", "")

if name == "SessionStart":
    print("Workshop repo: follow AGENTS.md. Build one stage at a time with the workshop-stage skill. "
          "Never read .env. Never edit tests/. The student runs git commit and git push themselves.")
    sys.exit(0)

tool = event.get("tool_name", "")
command = str((event.get("tool_input") or {}).get("command", ""))

# Rules for shell commands (the tool called Bash)
SHELL_RULES = [
    (r"\.env(?!\.example)\b", "Blocked: .env holds secret keys. Reading it would copy them into the model's context. Use .env.example instead."),
    (r"\bgit\s+(commit|push)\b", "Blocked: the student commits and pushes themselves (see HANDBOOK.md section 5)."),
    (r"\b(pip|uv)\s+(install|add)\b", "Blocked: this workshop uses only the dependencies in pyproject.toml."),
]

# Rules for file edits (the tool called apply_patch). We only look at the file names being changed,
# because the patch body itself may legitimately mention .env or git (for example in CODE_GUIDE.md).
PATCH_RULES = [
    (r"\*\*\* (Update|Add|Delete) File: [^\n]*\.env(?!\.example)\b", "Blocked: never write to .env. Only the student edits their secrets."),
    (r"\*\*\* (Update|Add|Delete) File: [^\n]*tests/", "Blocked: tests/ is the answer key. Change app/ code until the tests pass instead."),
]

# These git commands only look at file NAMES, never contents, so they are safe even with .env in them.
SAFE_SHELL_PREFIXES = ("git check-ignore", "git status", "git ls-files")
if tool == "Bash" and command.strip().startswith(SAFE_SHELL_PREFIXES) and not re.search(r"[;&|`\n]|\$\(", command):
    sys.exit(0)

rules = SHELL_RULES if tool == "Bash" else PATCH_RULES if tool == "apply_patch" else []
for pattern, reason in rules:
    if re.search(pattern, command):
        print(reason, file=sys.stderr)
        sys.exit(2)

sys.exit(0)
