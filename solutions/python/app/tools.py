"""EXERCISE C: tool use.

Claude never touches our data. It ASKS for a tool call, OUR code runs it,
and we send the result back. This module holds that loop.
"""
import json
import re
from typing import Any

from anthropic.types import Message

from app import config
from app.claude_service import SYSTEM_PROMPT, claude, log_usage, text_of
from app.shared import ORDERS, TOOL_DEFINITIONS, Order


def lookup_order(order_id: str) -> Order | None:
    """C1: the real business function. Plain code, no AI."""
    digits = re.sub(r"\D", "", order_id)
    return next((order for order in ORDERS if order["order_id"] == digits), None)


def run_tool(name: str, tool_input: dict) -> tuple[Any, bool]:
    """C2: route a tool request from Claude to our own code. Only tools listed here can run.

    Returns (result, is_error).
    """
    if name == "lookup_order":
        order_id = str(tool_input.get("order_id", ""))
        order = lookup_order(order_id)
        if order:
            return order, False
        return f"Order {order_id} was not found.", True
    return f"Unknown tool: {name}", True


MAX_TURNS = 5  # safety limit so a confused model can never loop forever


def run_tool_loop(**params: Any) -> tuple[Message, list[dict]]:
    """C3: the tool-use loop.

    Send the request. While Claude stops with "tool_use": run every requested
    tool, append Claude's turn and our tool results, and send again.
    Returns the final message and a log of every tool call we executed.
    """
    messages = list(params.pop("messages"))
    tool_calls: list[dict] = []

    for turn in range(MAX_TURNS):
        message = claude.messages.create(
            **params, model=config.MODEL, tools=TOOL_DEFINITIONS, messages=messages
        )
        log_usage(f"tool_loop turn {turn + 1}", message)

        if message.stop_reason != "tool_use":
            return message, tool_calls

        # 1) Add Claude's whole turn back, unchanged (text, thinking and tool_use blocks).
        messages.append({"role": "assistant", "content": message.content})

        # 2) Run every tool Claude asked for and answer each one by its id.
        results = []
        for block in message.content:
            if block.type != "tool_use":
                continue
            result, is_error = run_tool(block.name, block.input)
            tool_calls.append({"name": block.name, "input": block.input, "result": result, "is_error": is_error})
            print(f"[tool] {block.name}({json.dumps(block.input)}) error={is_error}", flush=True)
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result if isinstance(result, str) else json.dumps(result),
                "is_error": is_error,
            })

        # 3) Tool results go in a user message, and nothing else goes with them.
        messages.append({"role": "user", "content": results})

    raise RuntimeError(f"Tool loop did not finish after {MAX_TURNS} turns.")


def ask_about_orders(question: str) -> dict:
    """Ask a question that Claude can answer with our order data."""
    message, tool_calls = run_tool_loop(
        max_tokens=1024,
        system=SYSTEM_PROMPT + " Use the lookup_order tool for any question about a specific order.",
        messages=[{"role": "user", "content": question}],
    )
    return {"reply": text_of(message), "tool_calls": tool_calls}
