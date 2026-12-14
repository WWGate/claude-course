"""Helpers shared by the Exercise E agent and the final project workflow."""
import json
import os
import sys
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ResultMessage, SystemMessage, ToolUseBlock
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
SHARED_DIR = HERE.parents[1] / "shared"

# The SDK reads the key from the environment and does not load .env itself, so we do it here.
load_dotenv(HERE / ".env")
if "your-key-here" in os.environ.get("ANTHROPIC_API_KEY", "your-key-here"):
    sys.exit("Missing ANTHROPIC_API_KEY. Copy .env.example to .env and paste your API key.")

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
QUEUE: list[dict] = json.loads((SHARED_DIR / "day2-tickets.json").read_text(encoding="utf-8"))


@dataclass
class RunSummary:
    reply: str = ""
    tool_calls: list[str] = field(default_factory=list)
    turns: int = 0
    cost_usd: float = 0.0
    ok: bool = False


async def run_agent(stream: AsyncIterator) -> RunSummary:
    """Consume the agent's message stream: print each tool call as it happens and
    return the final result. This is all "running an agent" means for your code."""
    summary = RunSummary()
    try:
        async for message in stream:
            if isinstance(message, SystemMessage) and message.subtype == "init":
                broken = [s for s in message.data.get("mcp_servers", []) if s.get("status") in ("failed", "needs-auth")]
                if broken:
                    print(f"  MCP servers not available: {broken}", file=sys.stderr)
            elif isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock):
                        summary.tool_calls.append(block.name)
                        print(f"  tool  {block.name} {json.dumps(block.input, ensure_ascii=False)}")
            elif isinstance(message, ResultMessage):
                summary.turns = message.num_turns
                summary.cost_usd = message.total_cost_usd or 0.0
                summary.ok = message.subtype == "success" and not message.is_error
                summary.reply = (message.result or "") if summary.ok else f"Agent stopped: {message.result or message.subtype}"
    except Exception as err:  # the agent process could not start, or the run failed
        summary.reply = summary.reply or f"Agent failed: {err}"
    return summary


def first_line(email: str) -> str:
    return email.splitlines()[0][:90]
