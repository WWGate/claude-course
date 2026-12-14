"""Smoke test: starts the server the way a real MCP client does, and checks every tool.

Run from this folder:  python scripts/smoke.py
No API key and no Claude needed. To test a server written in another language:
    MCP_COMMAND=dotnet MCP_ARGS="run --project /path/to/SupportDesk.Mcp" python scripts/smoke.py
"""
import asyncio
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent.parent
shutil.rmtree(HERE / "data", ignore_errors=True)

COMMAND = os.environ.get("MCP_COMMAND", sys.executable)
ARGS = shlex.split(os.environ["MCP_ARGS"]) if os.environ.get("MCP_ARGS") else [str(HERE / "server.py")]

failures = 0


def check(name: str, passed: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if passed else 'FAIL'}  {name}{f'  ({detail})' if detail else ''}")
    if not passed:
        failures += 1


async def main() -> int:
    params = StdioServerParameters(command=COMMAND, args=ARGS, cwd=str(HERE))
    with open(os.devnull, "w") as devnull:
        async with stdio_client(params, errlog=devnull) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                async def call(name: str, arguments: dict) -> tuple[bool, str]:
                    result = await session.call_tool(name, arguments)
                    text = "".join(getattr(block, "text", "") for block in result.content)
                    return bool(result.is_error), text

                try:
                    tools = sorted(tool.name for tool in (await session.list_tools()).tools)
                except Exception:
                    tools = []  # a server with no tools registered yet does not answer tools/list
                check("server lists get_order and create_ticket",
                      "get_order" in tools and "create_ticket" in tools, ", ".join(tools) or "no tools yet")
                if failures:
                    print("\nRegister both tools (F1 and F2) first, then run the smoke test again.")
                    return 1

                is_error, text = await call("get_order", {"order_id": "1042"})
                check("get_order 1042 returns the order", not is_error and json.loads(text)["status"] == "shipped")

                is_error, text = await call("get_order", {"order_id": "9999"})
                check("get_order 9999 is an error result, not a crash", is_error, text)

                is_error, text = await call("create_ticket", {"order_id": "1042", "category": "refund", "priority": "medium", "summary": "Refund for order 1042."})
                check("refund of 84.50 USD is auto-approved", not is_error and json.loads(text)["status"] == "refund_auto_approved")

                is_error, text = await call("create_ticket", {"order_id": "1043", "category": "refund", "priority": "high", "summary": "Refund for order 1043."})
                check("refund of 219 USD waits for a human", not is_error and json.loads(text)["status"] == "pending_human_approval")

                is_error, text = await call("create_ticket", {"order_id": "1048", "category": "refund", "priority": "high", "summary": "Refund again."})
                check("already refunded order is rejected", is_error, text)

                is_error, text = await call("create_ticket", {"order_id": None, "category": "account", "priority": "low", "summary": "Change email address."})
                check("ticket without an order is created as open", not is_error and json.loads(text)["status"] == "open")

                # Stretch goal F3: a server without a resource or a prompt is still a valid server.
                async def optional(name: str, lister, expected: str) -> None:
                    try:
                        found = await lister()
                    except Exception:
                        found = []
                    ok = expected in found
                    print(f"{'PASS' if ok else 'SKIP'}  {name}{'' if ok else '  (stretch goal F3)'}")

                await optional("refund policy resource is listed",
                               lambda: _names(session.list_resources(), "resources", "uri"), "supportdesk://policies/refunds")
                await optional("triage-ticket prompt is listed",
                               lambda: _names(session.list_prompts(), "prompts", "name"), "triage-ticket")

    print("\nAll checks passed." if failures == 0 else f"\n{failures} check(s) failed.")
    return 0 if failures == 0 else 1


async def _names(awaitable, field: str, attr: str) -> list[str]:
    return [str(getattr(item, attr)) for item in getattr(await awaitable, field)]


sys.exit(asyncio.run(main()))
