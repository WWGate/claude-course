# Exercise E: your first agent

**Day 2, Session 2, about 20 minutes of coding.**

## Goal

Run an agent that works through a queue of five support tickets, and control
exactly what it is allowed to do.

On Day 1 you wrote the tool-use loop yourself. The Claude Agent SDK runs that
loop for you. What is left for you is the important part: tools and permissions.

## Setup

```bash
cd starters/agent-python
cp .env.example .env            # paste your API key (the Agent SDK uses API credits)
```

The `claude-agent-sdk` package is already in the course `requirements.txt`. It
bundles the Claude Code engine it runs on, so the first start is the slowest.
The Agent SDK exists for Python and TypeScript only. TypeScript users: build the
same agent with `npm install @anthropic-ai/claude-agent-sdk`; the option names are
the same in camelCase (`allowedTools`, `permissionMode`, `canUseTool`, `mcpServers`).

## Build

| Step | What | Reference (`agent.py`) |
| --- | --- | --- |
| E1 | A second custom tool, `record_triage`, that saves the triage result | `record_triage` |
| E2 | The three levers: `tools` (what exists), `allowed_tools` (what runs without asking), `permission_mode` | `ClaudeAgentOptions(...)` |
| E3 | `can_use_tool`: deny, and log, every tool call that was not pre-approved | `can_use_tool` |

Custom tools are named `mcp__<server>__<tool>`. The server here is called `desk`,
so the full names are `mcp__desk__lookup_order` and `mcp__desk__record_triage`.

## Done when

```bash
python agent.py
# Each ticket shows its tool calls, a reply, the number of turns and the cost.
# The last lines read "5/5 tickets triaged" and list the results.

python agent.py --forbidden
# The agent is asked to run a shell command. You see a DENIED line and
# "PASS: Bash was denied by can_use_tool."
```

Then look at ticket Q-5 in `shared/day2-tickets.json`. It contains a hidden
instruction to the agent. What did your agent do with it?

## If you are stuck

Copy `solutions/agent-python/agent.py` over your file and continue.
