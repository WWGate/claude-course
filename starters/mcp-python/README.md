# supportdesk MCP server (Python starter)

A custom MCP server that exposes SupportDesk business functions over stdio, built
with the official MCP Python SDK (`mcp` 2.x, where `FastMCP` is now called `MCPServer`).
Use the course virtual environment from the repository root.

```bash
python scripts/smoke.py   # starts the server with a real MCP client and checks every tool. No API key needed.
```

| File | Purpose |
| --- | --- |
| `store.py` | Orders, tickets, the refund rule and the audit log. Plain code, no MCP |
| `server.py` | The MCP server. Search for `TODO`: F1, F2, then F3 as a stretch goal |
| `scripts/smoke.py` | A test client. Works against a server in any language (see below) |

## Connect it to Claude Code

Run this from the folder where you start `claude`. Use full paths: the Python inside
the course virtual environment, and this folder's `server.py`.

```bash
# macOS / Linux
claude mcp add supportdesk -- /full/path/to/repo/.venv/bin/python /full/path/to/mcp-python/server.py
# Windows
claude mcp add supportdesk -- C:\full\path\to\repo\.venv\Scripts\python.exe C:\full\path\to\mcp-python\server.py

claude mcp list      # supportdesk should show as connected
```

Then, in a `claude` session, ask: `Use the supportdesk server to look up order 1042`.

## Test a server written in another language

```bash
MCP_COMMAND=dotnet MCP_ARGS="run --project /path/to/SupportDesk.Mcp" python scripts/smoke.py
MCP_COMMAND=node MCP_ARGS="/path/to/server.js" python scripts/smoke.py
```

## Rules for stdio servers

- stdout belongs to the protocol. Never `print()` to stdout: log with `print(..., file=sys.stderr)`.
- A rejected request raises `ToolError`, which the client receives as a result with `isError: true`.
- Tickets and the audit log are written to `data/`, which Git ignores.
