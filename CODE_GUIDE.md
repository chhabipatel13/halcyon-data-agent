# Code Guide: Halcyon Air Data Agent

## What this agent does

This programme answers questions about made-up Halcyon Air routes, flights and passenger comments. It asks a language model to plan, use data tools and write an answer. It checks the answer against the tool results and shows the steps in a web page.

## Every file in the repo

| File | Layer | What it does | Built in stage |
|---|---|---|---|
| `README.md` | Project guide | Introduces the project, setup, endpoints and data. | Starter |
| `HANDBOOK.md` | Workshop guide | Gives the workshop steps and publishing instructions. | Starter |
| `AGENTS.md` | Project rules | Tells Codex how to work in this beginner workshop. | Starter |
| `SETUP.md` | Setup guide | Explains how to prepare a laptop for the workshop. | Starter |
| `pyproject.toml` | Configuration | Lists Python requirements and pytest settings. | Starter |
| `uv.lock` | Dependencies | Locks the exact package versions used by uv. | Starter |
| `.env.example` | Configuration | Shows the environment variable names without real secrets. | Starter |
| `.gitignore` | Safety | Keeps secrets, environments and temporary files out of Git. | Starter |
| `.gitattributes` | Git configuration | Asks Git to normalise text file line endings. | Starter |
| `.codex/hooks.json` | Codex configuration | Runs the workshop guard at session start and before tools. | Starter |
| `.codex/hooks/guard.py` | Safety | Blocks shell commands that read `.env`, commit or push, and file edits to tests. | Starter |
| `.agents/skills/explain-code/SKILL.md` | Codex skill | Defines how to make this code guide. | Stage 6 |
| `.agents/skills/preflight-check/SKILL.md` | Codex skill | Lists checks to run before the student publishes. | Starter |
| `.agents/skills/tutor/SKILL.md` | Codex skill | Defines a short, beginner-friendly explanation format. | Starter |
| `.agents/skills/workshop-stage/SKILL.md` | Codex skill | Defines the build and test routine for each workshop stage. | Starter |
| `.agents/skills/workshop-stage/references/stage-1.md` | Stage specification | Specifies the table catalogue, description and row tools. | Stage 1 |
| `.agents/skills/workshop-stage/references/stage-2.md` | Stage specification | Specifies the ReAct tool-use loop. | Stage 2 |
| `.agents/skills/workshop-stage/references/stage-3.md` | Stage specification | Specifies structured planning and arithmetic features. | Stage 3 |
| `.agents/skills/workshop-stage/references/stage-4.md` | Stage specification | Specifies sentiment prediction from comments. | Stage 4 |
| `.agents/skills/workshop-stage/references/stage-5.md` | Stage specification | Specifies the judge and its retry. | Stage 5 |
| `.agents/skills/workshop-stage/references/stage-6.md` | Stage specification | Specifies this code guide. | Stage 6 |
| `app/__init__.py` | Python package | Marks `app` as a Python package. | Starter |
| `app/main.py` | API | Serves the page and handles health and chat requests. | Starter |
| `app/graph.py` | Orchestration | Runs the plan, act, judge and answer nodes. | Stages 2, 3, 5 |
| `app/llm.py` | Model access | Holds the asynchronous model calls and structured parsing. | Starter |
| `app/tools.py` | Tools | Loads tables and implements the agent's data tools. | Stages 1, 3, 4 |
| `app/predict.py` | Model | Classifies passenger comments, with an offline fallback. | Stage 4 |
| `app/schemas.py` | Data contracts | Defines validated request, tool, plan, verdict and state shapes. | Starter |
| `app/static/index.html` | Interface | Contains the chat page and renders answers and traces. | Starter |
| `data/routes.csv` | Data | Lists the eight routes and their distances and aircraft. | Starter |
| `data/flights.csv` | Data | Contains synthetic September 2026 flight records. | Starter |
| `data/feedback.csv` | Data | Contains synthetic passenger comments linked to flights. | Starter |
| `tests/test_stages.py` | Checks | Checks each stage with repeatable fake model responses. | Starter |
| `submission-qr.png` | Workshop asset | QR code shown in the handbook for the submission form. | Starter |

## The journey of one question

Example: "What is the average load factor for each route?"

1. The browser in `app/static/index.html`, inside `ask`, sends the question to `POST /api/chat`.
2. `app/main.py` receives it in `chat`, validates it as a `ChatRequest`, and calls `run_graph`.
3. `run_graph` in `app/graph.py` starts at `plan` and passes one `AgentState` between graph nodes.
4. `plan_node` asks `llm.parse` for a `Plan`, then puts the question and plan in `state.messages`.
5. `act_node` asks `llm.respond` what to do. The model can call `compute` with instructions to derive passengers divided by seats and group by route.
6. `run_tool` validates the JSON arguments with the tool's Pydantic model, then calls `compute`.
7. `compute` copies matching flight rows, calculates a load factor on each copy, and averages the values for each route.
8. `act_node` sends the result back to the model. When the model writes an answer, `judge_node` checks it against recorded tool results.
9. `answer_node` copies the draft to the final answer. `chat` returns the answer, plan, tool calls, verdict and trace for the page to display.

## Key workflows with code

### Tools and their schemas

`app/tools.py` - `TOOLS`

```python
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
```

Each registry entry connects a tool name to its argument model and Python function. Pydantic checks the arguments before a function receives them.

`app/tools.py` - `tool_schemas`

```python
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
```

This turns the registry's Pydantic models into JSON schemas that the model can read. The model uses them to choose a tool and shape its arguments.

`app/tools.py` - `run_tool`

```python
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
```

The model supplies a tool name and JSON text. `run_tool` checks the name, parses and validates the arguments, then returns either the tool result or a readable error.

### The ReAct loop

`app/graph.py` - `act_node`

```python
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
```

ReAct means the model reasons, acts by requesting a tool, then observes the returned result. The loop repeats until the model answers or reaches the fixed round limit.

### Planning with structured output

`app/graph.py` - `plan_node`

```python
state.plan = await llm.parse(PLANNER_INSTRUCTIONS, state.question, Plan)
state.log("plan", "; ".join(f"{s.step}. {s.tool}: {s.purpose}" for s in state.plan.steps))
state.messages = [{
    "role": "user",
    "content": f"Question: {state.question}\n\nPlan:\n{state.plan.model_dump_json(indent=2)}",
}]
return "act"
```

`llm.parse` asks the model for structured data rather than free-form text. The `Plan` model in `app/schemas.py` contains a goal and a list of `PlanStep` objects, each with a step number, tool name and purpose.

`app/llm.py` - `parse`

```python
async def parse(instructions: str, user_text: str, schema: type[T]) -> T:
    """Ask for a reply that must match a Pydantic class (structured output)."""
    response = await get_client().responses.parse(
        instructions=instructions,
        input=[{"role": "user", "content": user_text}],
        text_format=schema,
        **_common_params(),
    )
    return response.output_parsed
```

The `schema` parameter is the Pydantic class the result must match. `output_parsed` is returned as an instance of that class.

### Feature engineering

`app/tools.py` - `compute`

```python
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
```

Feature engineering means calculating useful columns from existing data. `compute` works on copied rows so calculated values do not change the cached table, then it aggregates the new or existing column.

### The predictive model

`app/tools.py` - `predict_sentiment`

```python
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
```

The tool limits the feedback rows, sends their comments to the classifier and counts the predicted labels. It includes `model_source` in its result so the answer can say whether Hugging Face or the offline fallback was used.

`app/predict.py` - `classify_comments`

```python
token = os.getenv("HF_TOKEN", "").strip()
if token:
    try:
        from huggingface_hub import InferenceClient

        client = InferenceClient(token=token, timeout=20)
        results = []
        for text in comments:
            top = client.text_classification(text, model=HF_MODEL)[0]
            results.append({"label": top.label.upper(), "score": round(float(top.score), 3)})
        return results, f"huggingface:{HF_MODEL}"
    except Exception as exc:
        print(f"[predict] Hugging Face call failed, using fallback: {exc}")
return ([_fallback(comment) for comment in comments], "fallback")
```

When a Hugging Face token is available, the function requests a label for each comment. If there is no token or the request fails, `_fallback` uses a small word list so the tool still works offline.

### LLM-as-a-judge

`app/graph.py` - `judge_node`

```python
evidence = "\n".join(
    f"- {call.tool}({call.arguments}) -> {call.result_preview}"
    for call in state.tool_calls
) or "- (no tools called)"
prompt = (
    f"Question: {state.question}\n\nTool results:\n{evidence}"
    f"\n\nDraft answer:\n{state.draft_answer}"
)
state.verdict = await llm.parse(JUDGE_INSTRUCTIONS, prompt, Verdict)
```

The judge compares the draft answer with evidence from the tools and returns a `Verdict`. That Pydantic model in `app/schemas.py` has a `grounded` flag, a score from 1 to 5 and feedback; one ungrounded answer can go back to `act` for a retry.

### Graph orchestration and state

`app/graph.py` - `NODES` and `run_graph`

```python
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
```

`NODES` maps each node name to a function. `run_graph` follows the name returned by each function and keeps a step limit so a bad path cannot loop forever.

`app/schemas.py` - `AgentState`

```python
class AgentState(BaseModel):
    """Everything the agent knows during one question.

    Each node in graph.py reads this object, updates a few fields, and
    returns the name of the next node. Nothing is hidden in global variables.
    """

    question: str
    plan: Plan | None = None
    messages: list[Any] = Field(default_factory=list)
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    draft_answer: str | None = None
    verdict: Verdict | None = None
```

`AgentState` is the shared notebook passed between nodes. It keeps the question, conversation, tool records, draft and verdict in one declared place.

### Async Python

`app/graph.py` - `act_node`

```python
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
```

An `async def` function can pause while waiting for work, and `await` lets other requests use the event loop during that pause. `asyncio.to_thread` runs the regular blocking Python tool away from the event loop.

### Safety

`.gitignore`

```gitignore
# Secrets: never commit these
.env
.env.*
!.env.example

# Python and uv
.venv/
__pycache__/
*.pyc
.pytest_cache/
```

The ignore rules keep the real secrets file and local Python files out of Git. `.codex/hooks/guard.py` also blocks shell commands that mention `.env` and commands that commit or push; the student handles those Git actions.

`app/graph.py` - run limits

```python
MAX_TOOL_ROUNDS = 6   # ReAct loop limit inside the act node
MAX_REVISIONS = 1     # how many times the judge may send the agent back
MAX_GRAPH_STEPS = 8   # safety net for the whole graph
```

These limits bound how many tool rounds, judge retries and graph nodes can run for one question. They make the agent's path easier to follow and prevent a runaway loop.

## Glossary

- **Agent**: a programme that uses a model and tools to complete a task.
- **Tool**: a Python function the model can ask the programme to run.
- **Schema**: a description of the fields and types that data must have.
- **Pydantic**: a Python library that checks data against model classes.
- **Structured output**: a model response that must fit a schema.
- **Plan**: a list of steps the agent intends to take.
- **ReAct**: a cycle of reasoning, tool action and observing results.
- **Tool call**: the model's request to run one named tool with arguments.
- **Feature engineering**: calculating a new useful data column from existing columns.
- **Aggregate**: a summary such as a sum, average, minimum or count.
- **Sentiment**: a label describing whether text sounds positive or negative.
- **Fallback**: a simpler backup used when the main model is unavailable.
- **LLM-as-a-judge**: using a model to review whether an answer is supported.
- **Async**: Python's way to wait for slow work without blocking other tasks.
- **Graph node**: one named step that updates state and chooses what runs next.

## Three things to try next

1. Add one more positive or negative word to the matching word set in `app/predict.py`, then ask about passenger feedback again.
2. Change a suggested prompt in `app/static/index.html` to ask a question you are curious about.
3. Add a new derived column to a `compute` call, such as fuel per passenger, and compare it by route.
