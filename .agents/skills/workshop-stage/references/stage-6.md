# Stage 6: A guide to your code

**Concept:** understanding code you did not type yourself. Codex reads the whole repo and writes
`CODE_GUIDE.md`, an exhaustive map of every file and the real code behind each workflow.

**Files you may edit:** create `CODE_GUIDE.md` at the repo root. Nothing else.

## Do this
Follow the `explain-code` skill in `.agents/skills/explain-code/SKILL.md` exactly, section by section.

## Check
`uv run pytest -k stage6` (1 test must pass)

## Try it
Open `CODE_GUIDE.md` in VS Code and press `Cmd+Shift+V` (Mac) or `Ctrl+Shift+V` (Windows) to read it
formatted. Then run the `preflight-check` skill before publishing to GitHub.
