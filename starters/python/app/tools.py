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
    # TODO C1: return the order in ORDERS whose "order_id" equals order_id, or None.
    # Tip: strip non-digits first (re.sub(r"\D", "", order_id)), so "#1042" and "1042" both work.
    return None


def run_tool(name: str, tool_input: dict) -> tuple[Any, bool]:
    """C2: route a tool request from Claude to our own code. Only tools listed here can run.

    Returns (result, is_error).
    """
    # TODO C2:
    #   If name is "lookup_order": read tool_input["order_id"], call lookup_order, and return
    #     (order, False)                          when found, or
    #     (f"Order {order_id} was not found.", True)  when not.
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

        # TODO C3:
        #   1. Append Claude's whole turn back, unchanged:
        #        messages.append({"role": "assistant", "content": message.content})
        #   2. For every block in message.content with block.type == "tool_use":
        #        - result, is_error = run_tool(block.name, block.input)
        #        - record it in tool_calls (name, input, result, is_error)
        #        - build a tool_result block:
        #            {"type": "tool_result", "tool_use_id": block.id,
        #             "content": <a string; json.dumps objects>, "is_error": is_error}
        #   3. Append ONE user message whose content is the list of tool_result blocks.
        raise NotImplementedError("TODO C3: implement the tool-use loop")

    raise RuntimeError(f"Tool loop did not finish after {MAX_TURNS} turns.")


def ask_about_orders(question: str) -> dict:
    """Ask a question that Claude can answer with our order data."""
    message, tool_calls = run_tool_loop(
        max_tokens=1024,
        system=SYSTEM_PROMPT + " Use the lookup_order tool for any question about a specific order.",
        messages=[{"role": "user", "content": question}],
    )
    return {"reply": text_of(message), "tool_calls": tool_calls}
