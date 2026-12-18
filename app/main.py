"""
main.py: the web server.

FastAPI turns Python functions into web addresses (endpoints):
  GET  /           the chat page (app/static/index.html)
  GET  /api/health a quick "is the server alive?" check
  POST /api/chat   send a question, get the agent's answer and trace

Run it with:  uv run uvicorn app.main:app --reload
Then open:    http://127.0.0.1:8000
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.graph import run_graph
from app.llm import MODEL
from app.schemas import ChatRequest, ChatResponse, TraceStep

app = FastAPI(title="Halcyon Air Data Agent")
STATIC = Path(__file__).parent / "static"


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "model": MODEL}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        state = await run_graph(request.message)
    except NotImplementedError as exc:
        return ChatResponse(
            answer=f"This part of the agent is not built yet: {exc}. Finish the next workshop stage, then ask again.",
            plan=None, tool_calls=[], verdict=None,
            trace=[TraceStep(node="error", detail="NotImplementedError")],
        )
    except Exception as exc:  # show the problem in the chat instead of a blank screen
        return ChatResponse(
            answer=f"Something went wrong: {type(exc).__name__}: {exc}",
            plan=None, tool_calls=[], verdict=None,
            trace=[TraceStep(node="error", detail=type(exc).__name__)],
        )
    return ChatResponse(
        answer=state.final_answer or "",
        plan=state.plan,
        tool_calls=state.tool_calls,
        verdict=state.verdict,
        trace=state.trace,
    )
