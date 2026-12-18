# Stage 1: Tools

**Concept:** a tool is a normal Python function the LLM can ask us to run. The LLM sends a tool name and
JSON arguments; Pydantic checks the arguments; we run the function and return a dictionary.

**Files you may edit:** `app/tools.py` (only the three functions below).
**Already done for you:** `load_table`, `apply_filters`, `TABLE_DESCRIPTIONS`, the `TOOLS` registry, `tool_schemas`, `run_tool`.

## Build these three functions in `app/tools.py`

### `list_tables(args: ListTablesArgs) -> dict`
Return `{"tables": [...]}` with one entry per key in `TABLE_DESCRIPTIONS`, in that order:
`{"name": <table name>, "description": <description>, "row_count": <len(load_table(name))>}`.

### `describe_table(args: DescribeTableArgs) -> dict`
Load `args.table` with `load_table`. For every column, in the CSV's column order, build
`{"name": <column>, "type": "number" or "text", "examples": <up to 3 distinct values, first-seen order>}`.
A column is `"number"` only if every value in it is an `int` or `float`; otherwise `"text"`.
Return `{"table": args.table, "row_count": <rows>, "columns": [...]}`.

### `read_rows(args: ReadRowsArgs) -> dict`
Filter `load_table(args.table)` with `apply_filters(rows, args.filters)`.
Return `{"table": args.table, "matched": <number of filtered rows>, "rows": <first args.limit filtered rows>}`.

## Check
`uv run pytest -k stage1` (4 tests must pass)

## Try it
The chat will still say the agent is not built yet: the ReAct loop comes in Stage 2.
Tell the student they can test a tool directly in the terminal:
`uv run python -c "from app.tools import run_tool; print(run_tool('list_tables', '{}'))"`
