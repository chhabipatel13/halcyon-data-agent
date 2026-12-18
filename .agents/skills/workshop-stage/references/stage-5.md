# Stage 5 (stretch): LLM-as-a-judge

**Concept:** a second model call grades the first one. The judge sees only the question, the tool
results and the draft answer, and returns a structured `Verdict`. If the answer is not grounded in the
evidence, the graph sends the agent back to `act` once to fix it.

**Files you may edit:** `app/graph.py` (only `judge_node`).

## Build `async def judge_node(state: AgentState) -> str`
1. `evidence` = one line per tool call: `f"- {c.tool}({c.arguments}) -> {c.result_preview}"`, joined with
   newlines, or `"- (no tools called)"` when there are none.
2. `prompt = f"Question: {state.question}\n\nTool results:\n{evidence}\n\nDraft answer:\n{state.draft_answer}"`
3. `state.verdict = await llm.parse(JUDGE_INSTRUCTIONS, prompt, Verdict)`
4. Log `("judge", f"grounded={state.verdict.grounded} score={state.verdict.score}: {state.verdict.feedback}")`
5. If not grounded and `state.revisions < MAX_REVISIONS`: add 1 to `state.revisions`, append
   `{"role": "user", "content": f"A reviewer rejected your answer: {state.verdict.feedback} Use the tools to fix it."}`
   to `state.messages`, and `return "act"`.
6. Otherwise `return "answer"`.

## Check
`uv run pytest -k stage5` (2 tests must pass)

## Try it
Ask a question and look for the green **grounded** badge. Then ask something the data cannot answer,
such as "What was the load factor in March 2025?", and watch the judge's feedback.
