"""
tools.py: the functions the agent is allowed to call.

An LLM can only produce text. A tool is a normal Python function that the
LLM can ask us to run by sending its name and arguments. We run it, then
send the result back so the LLM can keep reasoning.

This file has three parts:
  1. Data loading (given to you)
  2. The tool functions (you build these with Codex in Stages 1, 3 and 4)
  3. The tool registry: names, descriptions and JSON schemas (given to you)
"""

import csv
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from app.predict import classify_comments
from app.schemas import (
    ComputeArgs,
    DescribeTableArgs,
    Filter,
    ListTablesArgs,
    PredictSentimentArgs,
    ReadRowsArgs,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

TABLE_DESCRIPTIONS = {
    "routes": "One row per route Halcyon Air flies, with distance and launch year.",
    "flights": "One row per flight in September 2026: seats, passengers, fare, fuel and delay.",
    "feedback": "Free-text passenger comments linked to a flight. No ratings: use predict_sentiment.",
}


# ---------------------------------------------------------------------------
# 1. Data loading (given)
# ---------------------------------------------------------------------------

def _to_number(value: str) -> Any:
    """Turn '42' into 42 and '3.5' into 3.5. Leave other text alone."""
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


@lru_cache
def load_table(table: str) -> list[dict[str, Any]]:
    """Read data/<table>.csv into a list of dictionaries, one per row."""
    if table not in TABLE_DESCRIPTIONS:
        raise ValueError(f"Unknown table '{table}'. Use one of: {', '.join(TABLE_DESCRIPTIONS)}")
    with open(DATA_DIR / f"{table}.csv", newline="", encoding="utf-8") as f:
        return [{k: _to_number(v) for k, v in row.items()} for row in csv.DictReader(f)]


def apply_filters(rows: list[dict[str, Any]], filters: list[Filter]) -> list[dict[str, Any]]:
    """Keep only rows where every filter is true."""
    for flt in filters:
        target = _to_number(flt.value)
        if rows and flt.column not in rows[0]:
            raise ValueError(f"Unknown column '{flt.column}'")
        if flt.op == "==":
            rows = [r for r in rows if r[flt.column] == target]
        elif flt.op == "!=":
            rows = [r for r in rows if r[flt.column] != target]
        elif flt.op == ">":
            rows = [r for r in rows if r[flt.column] > target]
        elif flt.op == "<":
            rows = [r for r in rows if r[flt.column] < target]
        elif flt.op == ">=":
            rows = [r for r in rows if r[flt.column] >= target]
        elif flt.op == "<=":
            rows = [r for r in rows if r[flt.column] <= target]
    return rows


# ---------------------------------------------------------------------------
# 2. Tool functions
# ---------------------------------------------------------------------------

# --- Stage 1: catalogue and row tools ---------------------------------------

def list_tables(args: ListTablesArgs) -> dict:
    """Return every table name with its description and row count."""
    tables = []
    for name, description in TABLE_DESCRIPTIONS.items():
        tables.append({
            "name": name,
            "description": description,
            "row_count": len(load_table(name)),
        })
    return {"tables": tables}


def describe_table(args: DescribeTableArgs) -> dict:
    """Return column metadata: name, type, and up to 3 example values."""
    rows = load_table(args.table)
    columns = []
    if rows:
        for name in rows[0]:
            values = [row[name] for row in rows]
            examples = []
            for value in values:
                if value not in examples:
                    examples.append(value)
                if len(examples) == 3:
                    break
            column_type = "number" if all(isinstance(value, (int, float)) for value in values) else "text"
            columns.append({"name": name, "type": column_type, "examples": examples})
    return {"table": args.table, "row_count": len(rows), "columns": columns}


def read_rows(args: ReadRowsArgs) -> dict:
    """Return filtered rows, capped at args.limit."""
    rows = apply_filters(load_table(args.table), args.filters)
    return {"table": args.table, "matched": len(rows), "rows": rows[:args.limit]}


# --- Stage 3: feature engineering -------------------------------------------

def _operand(row: dict, token: str) -> float:
    """Read a number from a row column or from a numeric token."""
    if token in row:
        return float(row[token])
    try:
        return float(token)
    except ValueError:
        raise ValueError(f"'{token}' is neither a column nor a number")


def _aggregate(values: list[float], how: str) -> float:
    """Aggregate numeric values using the requested operation."""
    if how == "count":
        return len(values)
    if not values:
        return 0.0
    if how == "sum":
        return round(sum(values), 4)
    if how == "mean":
        return round(sum(values) / len(values), 4)
    if how == "min":
        return min(values)
    if how == "max":
        return max(values)
    raise ValueError(f"Unknown aggregate '{how}'")


def compute(args: ComputeArgs) -> dict:
    """Filter rows, add derived columns with arithmetic, then aggregate.

    Example: load factor per route
      derive    load_factor = passengers divide seats
      group_by  route
      aggregate mean of load_factor
    """
    rows = [dict(row) for row in apply_filters(load_table(args.table), args.filters)]
    for derive in args.derive:
        for row in rows:
            left = _operand(row, derive.left)
            right = _operand(row, derive.right)
            if derive.op == "add":
                row[derive.name] = left + right
            elif derive.op == "subtract":
                row[derive.name] = left - right
            elif derive.op == "multiply":
                row[derive.name] = left * right
            elif derive.op == "divide":
                row[derive.name] = left / right if right != 0 else 0.0

    if rows and args.column not in rows[0]:
        raise ValueError(f"Unknown column '{args.column}'")

    if args.group_by is None:
        values = [1.0 if args.aggregate == "count" else float(row[args.column]) for row in rows]
        result = _aggregate(values, args.aggregate)
    else:
        groups: dict[str, list[float]] = {}
        for row in rows:
            group = str(row[args.group_by])
            groups.setdefault(group, [])
            value = 1.0 if args.aggregate == "count" else float(row[args.column])
            groups[group].append(value)
        result = {group: _aggregate(values, args.aggregate) for group, values in sorted(groups.items())}

    return {
        "rows_used": len(rows),
        "derived_columns": [derive.name for derive in args.derive],
        "aggregate": f"{args.aggregate}({args.column})",
        "group_by": args.group_by,
        "result": result,
    }


# --- Stage 4: predictive model ----------------------------------------------

def predict_sentiment(args: PredictSentimentArgs) -> dict:
    """Run the sentiment model over feedback comments and summarise the labels."""
    rows = apply_filters(load_table("feedback"), args.filters)[: args.limit]
    predictions, source = classify_comments([row["comment"] for row in rows])
    per_row = []
    counts: dict[str, int] = {}
    for row, prediction in zip(rows, predictions):
        label = prediction["label"]
        per_row.append({
            "feedback_id": row["feedback_id"],
            "route": row["route"],
            "label": label,
            "score": prediction["score"],
        })
        counts[label] = counts.get(label, 0) + 1
    total = len(per_row)
    return {
        "model_source": source,
        "rows_scored": total,
        "counts": counts,
        "share_negative": round(counts.get("NEGATIVE", 0) / total, 3) if total else 0.0,
        "predictions": per_row,
    }


# ---------------------------------------------------------------------------
# 3. Tool registry (given)
# ---------------------------------------------------------------------------

class Tool(BaseModel):
    name: str
    description: str
    args_model: type[BaseModel]
    fn: Callable[[Any], dict]


TOOLS: dict[str, Tool] = {
    t.name: t
    for t in [
        Tool(name="list_tables", description="List every table in the Halcyon Air catalogue.", args_model=ListTablesArgs, fn=list_tables),
        Tool(name="describe_table", description="Get column names, types and example values for one table.", args_model=DescribeTableArgs, fn=describe_table),
        Tool(name="read_rows", description="Read rows from a table, with optional filters.", args_model=ReadRowsArgs, fn=read_rows),
        Tool(name="compute", description="Do arithmetic feature engineering on rows in memory, then aggregate (mean, sum, min, max, count), optionally grouped.", args_model=ComputeArgs, fn=compute),
        Tool(name="predict_sentiment", description="Predict POSITIVE or NEGATIVE sentiment for passenger feedback comments with a Hugging Face model, and count the labels.", args_model=PredictSentimentArgs, fn=predict_sentiment),
    ]
}


def _inline_refs(schema: dict) -> dict:
    """Pydantic puts nested models under $defs. Copy them inline so the schema is flat and easy to read."""
    defs = schema.pop("$defs", {})

    def walk(node: Any) -> Any:
        if isinstance(node, dict):
            if "$ref" in node:
                return walk(defs[node["$ref"].split("/")[-1]])
            return {k: walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node

    return walk(schema)


def tool_schemas() -> list[dict]:
    """The tool list in the format the OpenAI Responses API expects."""
    return [
        {
            "type": "function",
            "name": t.name,
            "description": t.description,
            "parameters": _inline_refs(t.args_model.model_json_schema()),
        }
        for t in TOOLS.values()
    ]


def run_tool(name: str, raw_arguments: str) -> dict:
    """Validate the LLM's arguments with Pydantic, run the tool, and never crash the agent."""
    if name not in TOOLS:
        return {"error": f"Unknown tool '{name}'"}
    tool = TOOLS[name]
    try:
        args = tool.args_model.model_validate(json.loads(raw_arguments or "{}"))
        return tool.fn(args)
    except NotImplementedError:
        return {"error": f"Tool '{name}' has not been built yet. Finish its workshop stage."}
    except (ValidationError, ValueError, KeyError, json.JSONDecodeError) as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}
