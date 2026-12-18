"""
llm.py: the only file that talks to the OpenAI API.

Keeping every API call in one place means you can read the key parameters
in one screen, and the tests can swap these two functions for fakes.

Key parameters you will see below:
  model             which model answers (set in .env as OPENAI_MODEL)
  instructions      the system prompt: rules the model must follow
  input             the conversation so far (user message, tool results)
  tools             the JSON schemas of the tools the model may call
  tool_choice       "auto" lets the model decide whether to call a tool
  max_output_tokens a hard cap on how long the reply can be
  reasoning.effort  how hard a reasoning model thinks (optional)
  text_format       a Pydantic class the reply must match (structured output)
"""

import os
from typing import Any, TypeVar

from dotenv import load_dotenv
from openai import AsyncOpenAI
from pydantic import BaseModel

load_dotenv()  # reads your .env file into environment variables

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
REASONING_EFFORT = os.getenv("OPENAI_REASONING_EFFORT", "").strip()
MAX_OUTPUT_TOKENS = 8000

T = TypeVar("T", bound=BaseModel)
_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    """Create the async client once and reuse it."""
    global _client
    if _client is None:
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError(
                "OPENAI_API_KEY is missing. Copy .env.example to .env and add your key."
            )
        _client = AsyncOpenAI()  # reads OPENAI_API_KEY from the environment
    return _client


def _common_params() -> dict[str, Any]:
    params: dict[str, Any] = {"model": MODEL, "max_output_tokens": MAX_OUTPUT_TOKENS}
    if REASONING_EFFORT:
        params["reasoning"] = {"effort": REASONING_EFFORT}
    return params


async def respond(instructions: str, input_items: list[Any], tools: list[dict]) -> Any:
    """One turn of the ReAct loop: the model either calls tools or answers."""
    return await get_client().responses.create(
        instructions=instructions,
        input=input_items,
        tools=tools,
        tool_choice="auto",
        **_common_params(),
    )


async def parse(instructions: str, user_text: str, schema: type[T]) -> T:
    """Ask for a reply that must match a Pydantic class (structured output)."""
    response = await get_client().responses.parse(
        instructions=instructions,
        input=[{"role": "user", "content": user_text}],
        text_format=schema,
        **_common_params(),
    )
    return response.output_parsed
