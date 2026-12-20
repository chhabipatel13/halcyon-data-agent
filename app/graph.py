"""
graph.py: the steps the agent follows, written as a small graph.

    plan ──> act ──> judge ──> answer ──> END
              ^        │
              └────────┘  (judge says "not grounded", one retry allowed)

Each node is an async function that takes the AgentState, updates it,
and returns the NAME of the next node. run_graph() just follows the names.
That is all "graph orchestration" means: explicit steps, explicit edges,
one shared state object, and a hard limit so the agent can never loop forever.
"""

import asyncio
import json
from typing import Awaitable, Callable

from app import llm
from app.schemas import AgentState, Plan, ToolCallRecord, Verdict
from app.tools import run_tool, tool_schemas

MAX_TOOL_ROUNDS = 6   # ReAct loop limit inside the act node
MAX_REVISIONS = 1     # how many times the judge may send the agent back
MAX_GRAPH_STEPS = 8   # safety net for the whole graph

AGENT_INSTRUCTIONS = """You are the Halcyon Air data agent. You answer questions about the airline's
tables (routes, flights, feedback) using ONLY the tools provided.
Rules:
- Never guess a number. Every number in your answer must come from a tool result.
- If you do not know the column names, call describe_table first.
- Use compute for any arithmetic (ratios, totals, averages). Do not do maths in your head.
- Use predict_sentiment for anything about how passengers feel.
- Follow the plan you are given, but you may skip steps that are not needed.
- Answer in 2 to 5 short sentences, and name the tool results you relied on."""

PLANNER_INSTRUCTIONS = """You plan how a data agent will answer a question about Halcyon Air.
Available tools: list_tables, describe_table, read_rows, compute, predict_sentiment.
Tables: routes, flights (seats, passengers, avg_fare_sgd, fuel_kg, delay_min, distance_km), feedback (comment text).
Write 2 to 5 steps. Each step names exactly one tool and its purpose.
Prefer compute for arithmetic such as load_factor = passengers / seats or revenue = passengers * avg_fare_sgd."""

JUDGE_INSTRUCTIONS = """You are a strict reviewer. Given a question, the tool results, and a draft answer,
decide if every number and claim in the draft is supported by the tool results.
grounded = true only if nothing is invented. score from 1 (made up) to 5 (fully supported).
feedback = one sentence telling the agent what to fix, or 'Looks good.'"""


# ---------------------------------------------------------------------------
# Nodes
# ---------------------------------------------------------------------------

async def plan_node(state: AgentState) -> str:
    """Chain-of-thought made visible: write a structured plan before acting."""
    state.plan = await llm.parse(PLANNER_INSTRUCTIONS, state.question, Plan)
    state.log("plan", "; ".join(f"{s.step}. {s.tool}: {s.purpose}" for s in state.plan.steps))
    state.messages = [{
        "role": "user",
        "content": f"Question: {state.question}\n\nPlan:\n{state.plan.model_dump_json(indent=2)}",
    }]
    return "act"


async def act_node(state: AgentState) -> str:
    """ReAct: the model Reasons, picks a tool (Act), we run it, it reads the result (Observe). Repeat."""
    for round_number in range(1, MAX_TOOL_ROUNDS + 1):
        response = await llm.respond(AGENT_INSTRUCTIONS, state.messages, tool_schemas())
        state.messages.extend(response.output)
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            state.draft_answer = response.output_text
            state.log("act", f"answered after {round_number - 1} tool round(s)")
            return "judge"

        for call in calls:
            result = await asyncio.to_thread(run_tool, call.name, call.arguments)
            result_text = json.dumps(result, default=str)
            state.messages.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result_text,
            })
            state.tool_calls.append(ToolCallRecord(
                tool=call.name,
                arguments=json.loads(call.arguments or "{}"),
                result_preview=result_text[:400],
            ))
            state.log("act", f"called {call.name}")

    state.draft_answer = "I ran out of tool rounds before reaching an answer. Try a narrower question."
    state.log("act", "stopped: tool round limit reached")
    return "judge"


async def judge_node(state: AgentState) -> str:
    """LLM-as-a-judge: a second model call checks the draft against the evidence."""
    evidence = "\n".join(
        f"- {call.tool}({call.arguments}) -> {call.result_preview}"
        for call in state.tool_calls
    ) or "- (no tools called)"
    prompt = (
        f"Question: {state.question}\n\nTool results:\n{evidence}"
        f"\n\nDraft answer:\n{state.draft_answer}"
    )
    state.verdict = await llm.parse(JUDGE_INSTRUCTIONS, prompt, Verdict)
    state.log(
        "judge",
        f"grounded={state.verdict.grounded} score={state.verdict.score}: {state.verdict.feedback}",
    )
    if not state.verdict.grounded and state.revisions < MAX_REVISIONS:
        state.revisions += 1
        state.messages.append({
            "role": "user",
            "content": f"A reviewer rejected your answer: {state.verdict.feedback} Use the tools to fix it.",
        })
        return "act"
    return "answer"


async def answer_node(state: AgentState) -> str:
    """Finish: copy the draft into the final answer."""
    state.final_answer = state.draft_answer or "No answer was produced."
    state.log("answer", "done")
    return "END"


# ---------------------------------------------------------------------------
# The graph runner (given)
# ---------------------------------------------------------------------------

NODES: dict[str, Callable[[AgentState], Awaitable[str]]] = {
    "plan": plan_node,
    "act": act_node,
    "judge": judge_node,
    "answer": answer_node,
}


async def run_graph(question: str, start: str = "plan") -> AgentState:
    state = AgentState(question=question)
    node, steps = start, 0
    while node != "END":
        steps += 1
        if steps > MAX_GRAPH_STEPS:
            state.final_answer = state.draft_answer or "Stopped: the graph took too many steps."
            state.log("graph", "stopped: step limit reached")
            break
        node = await NODES[node](state)
    return state


