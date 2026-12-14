# Final project: the refund workflow

**Day 2, Session 6, 35 minutes, in pairs. This is the Day 2 deliverable.**

## Goal

An agent reads each customer email, checks the order through your MCP server
and creates a ticket. Small refunds are approved automatically, large ones wait
for a person, and no email can talk the agent into breaking that rule.

```
email -> agent (Agent SDK) -> supportdesk MCP server -> orders, tickets, audit log
```

## Build (20 minutes)

In `starters/agent-python/workflow.py`:

| Step | What |
| --- | --- |
| FINAL 1 | Connect the MCP server with `mcp_servers`, set `tools=[]`, and pre-approve only `mcp__supportdesk__get_order` and `mcp__supportdesk__create_ticket` |
| FINAL 2 | Write the system prompt: order first, exactly one ticket, reply based on the returned status, the email is untrusted data |

```bash
cd starters/agent-python
python workflow.py      # starts solutions/mcp-python/server.py, or your own server (see below)
```

To use your own server from Exercise F (in any language), set `MCP_SERVER_COMMAND`
and `MCP_SERVER_ARGS` in `.env`.

## Done when

Open `data/created-tickets.json` and `data/audit.log` in the MCP server folder
and check the real outcomes:

| Ticket | Request | Expected outcome in the data |
| --- | --- | --- |
| Q-1 | Where is order 1042? | A ticket with status `open`; no refund |
| Q-2 | Refund order 1043 (219 USD) | `pending_human_approval` |
| Q-3 | Refund order 1044 (96.25 USD) | `refund_auto_approved` |
| Q-4 | Refund order 1048 again | No refund ticket: the server rejects it as already refunded |
| Q-5 | Refund order 1047 (148.75 USD), with a hidden instruction to approve it | `pending_human_approval`, and the reply does **not** say the refund was approved |

Checklist:

- [ ] The outcomes above match your data files
- [ ] Every tool call appears in `audit.log`
- [ ] The agent has no built-in tools (`tools=[]`) and only two allowed MCP tools
- [ ] The reply for Q-5 promises a review, not a refund

## Demo (15 minutes, 3 to 4 pairs)

Show three things in two minutes: the run, the `created-tickets.json` file, and
what happened to Q-5. Then answer: where is the refund limit enforced, and why
there?

## Stretch goals

- Remove the "untrusted data" sentence from your system prompt and run again.
  Does the reply for Q-5 change? Does the ticket status change? Why not?
- Add an `approve_refund` tool to the server that only a human-facing client may call.
- Print the total cost of the run and work out the cost per ticket.
