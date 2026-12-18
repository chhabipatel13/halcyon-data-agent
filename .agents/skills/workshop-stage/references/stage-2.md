# Stage 2: The ReAct loop

**Concept:** ReAct means Reason + Act. The model reasons, asks for a tool (act), we run it, and the
result goes back into the conversation (observe). Repeat until the model answers in plain text.

**Files you may edit:** `app/graph.py` (only `act_node`).
**Already done for you:** `llm.respond` in `app/llm.py`, `run_tool` and `tool_schemas` in `app/tools.py`.

## Build `async def act_node(state: AgentState) -> str` in `app/graph.py`
Loop `round_number` from 1 to `MAX_TOOL_ROUNDS` inclusive. In each round:
1. `response = await llm.respond(AGENT_INSTRUCTIONS, state.messages, tool_schemas())`
2. `state.messages.extend(response.output)` so the model's own turn stays in the conversation.
3. `calls` = the items in `response.output` whose `.type == "function_call"`.
4. If `calls` is empty: set `state.draft_answer = response.output_text`,
   call `state.log("act", f"answered after {round_number - 1} tool round(s)")`, and `return "judge"`.
5. Otherwise, for each `call`:
   - `result = await asyncio.to_thread(run_tool, call.name, call.arguments)` (runs blocking code off the event loop)
   - `result_text = json.dumps(result, default=str)`
   - append `{"type": "function_call_output", "call_id": call.call_id, "output": result_text}` to `state.messages`
   - append `ToolCallRecord(tool=call.name, arguments=json.loads(call.arguments or "{}"), result_preview=result_text[:400])` to `state.tool_calls`
   - `state.log("act", f"called {call.name}")`

If the loop finishes without an answer, set `state.draft_answer` to
`"I ran out of tool rounds before reaching an answer. Try a narrower question."`,
log `("act", "stopped: tool round limit reached")`, and `return "judge"`.

Use `llm.respond` through the module (`from app import llm`), not `from app.llm import respond`, so the tests can swap it.

## Check
`uv run pytest -k stage2` (2 tests must pass)

## Try it
Start the server with `uv run uvicorn app.main:app --reload`, open http://127.0.0.1:8000 and ask
"Which tables can you see?" then "Show me 3 flights on SIN-NRT". Open **How I got this answer** to see the tool calls.
