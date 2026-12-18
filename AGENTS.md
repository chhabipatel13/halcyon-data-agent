# AGENTS.md: rules for Codex in this repository

This repo is a beginner workshop project: **Halcyon Air Data Agent**, a small enterprise agent that
answers questions about a fictional airline's tables. The person driving you may be writing Python
for the first time. Your job is to build exactly what each stage asks for, and teach while you do it.

## The one rule that matters most
**Build only what the current stage spec says.** Stage specs live in
`.agents/skills/workshop-stage/references/stage-N.md`. When the student asks for a stage, use the
`workshop-stage` skill. Do not add features, refactor other files, rename things, or "improve" code
outside the stage's listed files, even if you think it would help.

## Hard limits
- Never open, print, copy or edit `.env`. It holds secret API keys. `.env.example` is fine to read.
- Never edit anything in `tests/`. The tests are the answer key. Change `app/` code until they pass.
- Never run `git commit` or `git push`. The student does this themselves so the work is theirs.
- Never install packages or add dependencies. Everything needed is already in `pyproject.toml`.
- Never create new files, except `CODE_GUIDE.md` in Stage 6.
- No LangChain, LangGraph, pandas or other frameworks. The point is to see how agents work underneath.

## How to write code here
- Python 3.11+, type hints on every function, Pydantic models from `app/schemas.py` for all data shapes.
- Keep functions short and readable. Prefer a plain `for` loop over a clever one-liner.
- Every new function gets a one-line docstring in plain English.
- Match the names, signatures and return shapes in the stage spec exactly. The tests check them.
- British spelling in comments and docs (behaviour, organise, programme).

## Commands
| What | Command |
|---|---|
| Install everything | `uv sync` |
| Check one stage | `uv run pytest -k stage1` (stage2, stage3 ...) |
| Check everything | `uv run pytest` |
| Start the server | `uv run uvicorn app.main:app --reload` then open http://127.0.0.1:8000 |

## Map of the code
| Layer | File | Role |
|---|---|---|
| Interface | `app/static/index.html` | Chat UI. Shows answer, plan, tools called, judge verdict |
| API | `app/main.py` | FastAPI server: `/`, `/api/health`, `/api/chat` |
| Orchestration | `app/graph.py` | The graph: plan -> act (ReAct loop) -> judge -> answer |
| Reasoning | `app/llm.py` | The only file that calls the model (via OpenRouter) |
| Tools | `app/tools.py` | Functions the agent can call, plus their JSON schemas |
| Model | `app/predict.py` | Hugging Face sentiment model, with an offline fallback |
| Contracts | `app/schemas.py` | Every Pydantic model: tool args, plan, verdict, agent state |
| Data | `data/*.csv` | Synthetic Halcyon Air tables: routes, flights, feedback |

## Teaching mode
After you finish any change, end your reply with a short section called **What just happened**:
3 to 5 plain-English bullets a beginner can follow, naming the agent concept involved
(tool, ReAct loop, structured output, graph node, LLM-as-a-judge) and the file and function you changed.
If the student asks "what does this mean", use the `tutor` skill.
