# SupportDesk agent starter (Python, Claude Agent SDK)

Uses the course virtual environment from the repository root. The Agent SDK uses
your **API key and API credits**, not your Claude Pro plan.

```bash
cp .env.example .env         # paste your API key
python agent.py              # Exercise E: triage the 5 tickets in shared/day2-tickets.json
python agent.py --forbidden  # Exercise E: show that a tool that is not allowed is refused
python workflow.py           # Final project: the refund workflow, using the MCP server
```

| File | Purpose | Exercise |
| --- | --- | --- |
| `common.py` | Loads `.env` and the ticket queue; prints tool calls; returns the result | (done) |
| `agent.py` | An agent with custom tools and a permission callback. TODO E1 to E3 | E |
| `workflow.py` | The same loop, connected to the supportdesk MCP server. TODO FINAL 1 and 2 | Final project |

`python workflow.py` starts the Python reference server in `../mcp-python`. To use a
server you wrote in another language, add `MCP_SERVER_COMMAND` and `MCP_SERVER_ARGS` to `.env`.

You will see a Python warning named `CanUseToolShadowedWarning`. It is expected: it says
that tools listed in `allowed_tools` run without calling the `can_use_tool` callback.
