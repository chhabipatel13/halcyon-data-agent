"""
schemas.py: the shapes of every piece of data in the agent.

Pydantic models are Python classes that check their own data. If the LLM
sends a tool argument with the wrong type, Pydantic raises a clear error
instead of letting bad data flow deeper into the program.

Read this file first. Every other file imports from here.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. API shapes (what the browser sends and receives)
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    """What the chat UI sends to POST /api/chat."""

    message: str = Field(min_length=1, max_length=2000)


class ToolCallRecord(BaseModel):
    """One tool the agent used, kept so the UI can show it."""

    tool: str
    arguments: dict[str, Any]
    result_preview: str


class TraceStep(BaseModel):
    """One line in the agent's trace: which node ran and what it did."""

    node: str
    detail: str


# ---------------------------------------------------------------------------
# 2. Tool argument shapes (what the LLM must send when it calls a tool)
# ---------------------------------------------------------------------------

class Filter(BaseModel):
    """A single row filter, e.g. route == SIN-NRT or delay_min > 30."""

    column: str = Field(description="Exact column name, e.g. 'route'")
    op: Literal["==", "!=", ">", "<", ">=", "<="] = Field(description="Comparison operator")
    value: str = Field(description="Value to compare against, always sent as text, e.g. 'SIN-NRT' or '30'")


class ListTablesArgs(BaseModel):
    """list_tables takes no arguments."""


class DescribeTableArgs(BaseModel):
    table: str = Field(description="Table name from list_tables, e.g. 'flights'")


class ReadRowsArgs(BaseModel):
    table: str = Field(description="Table name, e.g. 'flights'")
    filters: list[Filter] = Field(default_factory=list, description="Optional filters, all must match")
    limit: int = Field(default=20, ge=1, le=200, description="Maximum rows to return")


class Derive(BaseModel):
    """A new column built with arithmetic, e.g. load_factor = passengers / seats."""

    name: str = Field(description="Name of the new column, e.g. 'load_factor'")
    left: str = Field(description="A column name")
    op: Literal["add", "subtract", "multiply", "divide"]
    right: str = Field(description="A column name OR a number written as text, e.g. 'seats' or '100'")


class ComputeArgs(BaseModel):
    table: str = Field(description="Table name, e.g. 'flights'")
    filters: list[Filter] = Field(default_factory=list)
    derive: list[Derive] = Field(default_factory=list, description="New columns to create, in order")
    group_by: str | None = Field(default=None, description="Optional column to group by, e.g. 'route'")
    aggregate: Literal["mean", "sum", "min", "max", "count"]
    column: str = Field(description="Column (original or derived) to aggregate")


class PredictSentimentArgs(BaseModel):
    filters: list[Filter] = Field(default_factory=list, description="Filters on the feedback table")
    limit: int = Field(default=25, ge=1, le=50)


# ---------------------------------------------------------------------------
# 3. Reasoning shapes (structured outputs the LLM must return)
# ---------------------------------------------------------------------------

ToolName = Literal["list_tables", "describe_table", "read_rows", "compute", "predict_sentiment"]


class PlanStep(BaseModel):
    step: int
    tool: ToolName
    purpose: str


class Plan(BaseModel):
    """The plan the agent writes before it touches any data."""

    goal: str
    steps: list[PlanStep]


class Verdict(BaseModel):
    """LLM-as-a-judge result: is the draft answer supported by the tool results?"""

    grounded: bool
    score: int = Field(ge=1, le=5)
    feedback: str


# ---------------------------------------------------------------------------
# 4. Agent state (the single object that flows through the graph)
# ---------------------------------------------------------------------------

class AgentState(BaseModel):
    """Everything the agent knows during one question.

    Each node in graph.py reads this object, updates a few fields, and
    returns the name of the next node. Nothing is hidden in global variables.
    """

    question: str
    plan: Plan | None = None
    messages: list[Any] = Field(default_factory=list)  # conversation sent to the LLM
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    draft_answer: str | None = None
    verdict: Verdict | None = None
    revisions: int = 0
    trace: list[TraceStep] = Field(default_factory=list)
    final_answer: str | None = None

    def log(self, node: str, detail: str) -> None:
        self.trace.append(TraceStep(node=node, detail=detail))


class ChatResponse(BaseModel):
    """What POST /api/chat returns to the UI."""

    answer: str
    plan: Plan | None
    tool_calls: list[ToolCallRecord]
    verdict: Verdict | None
    trace: list[TraceStep]
