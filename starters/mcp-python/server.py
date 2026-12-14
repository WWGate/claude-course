"""EXERCISE F: supportdesk, a custom MCP server.

It exposes SupportDesk business functions to ANY MCP client: Claude Code,
your Agent SDK agent, or another team's application.

Run:  python server.py   (it then waits for a client on stdin/stdout)
Read store.py first: that is the business system. You write the adapter, not the rule.
"""
import sys
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from store import REFUND_APPROVAL_LIMIT, BusinessRuleError, Category, Order, Priority, Ticket, audit, create_ticket, get_order

server = MCPServer("supportdesk", version="1.0.0")

# TODO F1: register a read-only tool named "get_order" with the @server.tool(...) decorator.
#   decorator: name="get_order", title, a description of 3 to 4 sentences (what it does, when
#              to use it, what it returns, what it cannot do), and
#              annotations=ToolAnnotations(readOnlyHint=True).
#   function:  def get_order_tool(order_id: Annotated[str, Field(description="...")]) -> Order:
#              call get_order(order_id), then audit("get_order", {"order_id": order_id},
#              "found" or "not_found"). Return the order, or raise ToolError(f"Order {order_id}
#              was not found.") so the client receives an error result instead of a crash.


# TODO F2: register a tool named "create_ticket" that writes.
#   parameters:  order_id (str | None), category (Category), priority (Priority), summary (str),
#                each with Annotated[..., Field(description="...")].
#   description: say that refunds above REFUND_APPROVAL_LIMIT USD get status
#                "pending_human_approval", and that the result holds the final status.
#   body:        try: ticket = create_ticket(order_id, category, priority, summary)
#                except BusinessRuleError as err: audit it as "rejected: ..." and raise ToolError(str(err))
#                audit("create_ticket", {...}, ticket["status"]) and return the ticket.
#   Do NOT write the refund rule here: store.py already enforces it.


# TODO F3 (stretch): with @server.resource("supportdesk://policies/refunds", ...), return the
#   refund policy as markdown text. With @server.prompt(name="triage-ticket", ...), add a
#   prompt function that takes an `email` argument and returns the instruction text.


if __name__ == "__main__":
    print("supportdesk MCP server running on stdio", file=sys.stderr, flush=True)
    server.run()  # stdio transport by default
