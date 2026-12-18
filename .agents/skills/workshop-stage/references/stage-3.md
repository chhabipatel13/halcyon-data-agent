# Stage 3: Planning and feature engineering

**Concepts:** chain-of-thought made visible as a structured plan (the model must return a `Plan`
object, not free text), and feature engineering: building new columns with arithmetic in memory.

**Files you may edit:** `app/graph.py` (only `plan_node`) and `app/tools.py` (only `compute`, plus the two
helpers `_operand` and `_aggregate` placed directly above it).

## 1. `async def plan_node(state: AgentState) -> str` in `app/graph.py`
1. `state.plan = await llm.parse(PLANNER_INSTRUCTIONS, state.question, Plan)`
2. Log `("plan", "; ".join(f"{s.step}. {s.tool}: {s.purpose}" for s in state.plan.steps))`
3. Set `state.messages` to a one-item list:
   `{"role": "user", "content": f"Question: {state.question}\n\nPlan:\n{state.plan.model_dump_json(indent=2)}"}`
4. `return "act"`

## 2. Helpers in `app/tools.py`
- `_operand(row: dict, token: str) -> float`: if `token` is a key in `row`, return `float(row[token])`.
  Otherwise try `float(token)`. If that fails, raise `ValueError(f"'{token}' is neither a column nor a number")`.
- `_aggregate(values: list[float], how: str) -> float`: `"count"` returns `len(values)`. For an empty list
  return `0.0`. `"sum"` and `"mean"` are rounded to 4 decimal places. `"min"` and `"max"` as normal.

## 3. `compute(args: ComputeArgs) -> dict` in `app/tools.py`
1. `rows` = a copy of each filtered row: `[dict(r) for r in apply_filters(load_table(args.table), args.filters)]`
   (copies, so the cached table is never changed).
2. For each `d` in `args.derive`, in order, for each row: `a = _operand(row, d.left)`, `b = _operand(row, d.right)`,
   then `row[d.name]` = `a + b`, `a - b`, `a * b`, or `a / b` (use `0.0` when `b == 0`) for
   `add`, `subtract`, `multiply`, `divide`.
3. If rows exist and `args.column` is not in `rows[0]`, raise `ValueError(f"Unknown column '{args.column}'")`.
4. Without `group_by`: values are `float(r[args.column])` for each row (for `count`, use `1.0` per row);
   `result = _aggregate(values, args.aggregate)`.
   With `group_by`: collect values per `str(r[args.group_by])`, then
   `result = {group: _aggregate(values, args.aggregate) for group, values in sorted(groups.items())}`.
5. Return `{"rows_used": len(rows), "derived_columns": [d.name for d in args.derive],
   "aggregate": f"{args.aggregate}({args.column})", "group_by": args.group_by, "result": result}`.

## Check
`uv run pytest -k stage3` (3 tests must pass)

## Try it
Ask the chat "What is the average load factor for each route?" and "Which route earns the most revenue
per km flown?" Open **How I got this answer** and read the plan the agent wrote before it acted.
