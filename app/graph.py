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
    # TODO (Stage 3): replace this placeholder with a real structured plan from llm.parse.
    # For now we skip planning and pass the question straight to the act node.
    state.messages = [{"role": "user", "content": state.question}]
    state.log("plan", "skipped (Stage 3 not built yet)")
    return "act"


async def act_node(state: AgentState) -> str:
    """ReAct: the model Reasons, picks a tool (Act), we run it, it reads the result (Observe). Repeat."""
    # TODO (Stage 2): see .agents/skills/workshop-stage/references/stage-2.md
    raise NotImplementedError("Stage 2: act_node (the ReAct loop)")


async def judge_node(state: AgentState) -> str:
    """LLM-as-a-judge: a second model call checks the draft against the evidence."""
    # TODO (Stage 5, stretch): replace this placeholder with an LLM-as-a-judge check.
    state.log("judge", "skipped (Stage 5 not built yet)")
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


