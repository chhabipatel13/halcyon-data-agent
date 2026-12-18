---
name: explain-code
description: Write CODE_GUIDE.md, a beginner-friendly guide to how this agent's code works, with an exhaustive file list and the exact code excerpts behind each key workflow. Use for workshop Stage 6 or when the student asks for a guide to the codebase.
---

# Write CODE_GUIDE.md

Write one file, `CODE_GUIDE.md`, at the repository root. Read every file before writing. Quote real
code from the repo; never invent code that is not there. Keep each excerpt under 25 lines and add the
file path and function name above it.

## Required sections, in this order
1. **What this agent does**: 3 sentences, no jargon.
2. **Every file in the repo**: a table with columns `File | Layer | What it does | Built in stage`.
   Include every tracked file: `README.md`, `HANDBOOK.md`, `AGENTS.md`, `pyproject.toml`, `uv.lock`,
   `.env.example`, `.gitignore`, `.codex/hooks.json`, `.codex/hooks/guard.py`, every `SKILL.md` and
   stage spec under `.agents/skills/`, every file in `app/`, `app/static/index.html`, every CSV in
   `data/`, and `tests/test_stages.py`. Write paths exactly like `app/main.py`.
3. **The journey of one question**: follow "What is the average load factor for each route?" from the
   browser to the answer, numbered step by step, naming the function at each step.
4. **Key workflows with code**, one subsection each, with the real excerpt and 2 to 3 sentences of explanation:
   - Tools and their schemas (`TOOLS`, `tool_schemas`, `run_tool` in `app/tools.py`)
   - The ReAct loop (`act_node` in `app/graph.py`)
   - Planning with structured output (`plan_node`, `llm.parse`, the `Plan` model)
   - Feature engineering (`compute` in `app/tools.py`)
   - The predictive model (`predict_sentiment`, `classify_comments`)
   - LLM-as-a-judge (`judge_node`, the `Verdict` model)
   - Graph orchestration and state (`run_graph`, `NODES`, `AgentState`)
   - Async Python (`async def`, `await`, `asyncio.to_thread`)
   - Safety (`.gitignore`, `.codex/hooks/guard.py`, limits like `MAX_TOOL_ROUNDS`)
5. **Glossary**: 10 to 15 terms a beginner met today, one line each.
6. **Three things to try next**: small, concrete changes the student could make on their own.

Then run `uv run pytest -k stage6` and fix the guide until it passes.
