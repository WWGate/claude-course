# Exercise F: a custom MCP server

**Day 2, Session 4, about 25 minutes of coding.**

## Goal

Turn SupportDesk business functions into an MCP server, `supportdesk`, that any
MCP client can use: Claude Code today, your agent in the final project.

## Part 1: connect a standard server (5 minutes)

```bash
claude mcp add --transport http claude-code-docs https://code.claude.com/docs/mcp
claude mcp list                  # should show: claude-code-docs ... Connected
claude
> Use the claude-code-docs server to look up what MCP_TIMEOUT does
claude mcp remove claude-code-docs
```

## Part 2: build your own (20 minutes)

```bash
cd starters/mcp-python
```

| Step | What | Reference (`server.py`) |
| --- | --- | --- |
| F1 | `get_order`: a read-only tool | first `@server.tool` |
| F2 | `create_ticket`: a tool that writes; the refund rule is enforced in `store.py` | second `@server.tool` |
| F3 (stretch) | A resource for the refund policy and a `triage-ticket` prompt | `@server.resource`, `@server.prompt` |

Rules that apply in every language:

1. On a stdio server, stdout belongs to the protocol. Log to stderr only.
2. A failed lookup is a result with `isError: true` and a clear message, not a crash.
   In the Python SDK you raise `ToolError("...")` and the SDK sends that result.
3. Business rules live in your code. The refund amount comes from the order
   record, never from the tool arguments.
4. Write every tool call to an audit log.

## Done when

```bash
python scripts/smoke.py
# The seven tool checks PASS (the last two show SKIP until stretch goal F3), including:
#   refund of 84.50 USD is auto-approved
#   refund of 219 USD waits for a human
#   already refunded order is rejected

# macOS / Linux, with the virtual environment active
# (Windows: use the full path to .venv\Scripts\python.exe and to server.py)
claude mcp add supportdesk -- "$VIRTUAL_ENV/bin/python" "$(pwd)/server.py"
claude
> Use the supportdesk server to look up order 1042
```

## In your stack

MCP has official SDKs for TypeScript, Python, C#, Java and other languages. Build the
same two tools with your language's SDK, then test your server with the same
client:

```bash
cd solutions/mcp-python
MCP_COMMAND=<your command> MCP_ARGS="<your args>" python scripts/smoke.py
```

## If you are stuck

Use the finished server in `solutions/mcp-python`.
