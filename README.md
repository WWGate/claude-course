# SupportDesk: course project

Course: **Claude: Advanced Development & Enterprise Integration**.

You will add AI features to SupportDesk, the support system of a small online
electronics shop. By the end of Day 1 your service has one endpoint that reads a
customer email, looks up the order, and returns structured JSON. By the end of
Day 2 an agent handles refund requests through your own MCP server.

## What is in this repository

| Folder | What it is |
| --- | --- |
| `shared/` | Language-neutral files every stack uses: raw HTTP requests, JSON schemas, the tool definition, orders and sample tickets |
| `exercises/` | One handout per exercise: A, B, C, Lab 1 (Day 1) and D, E, F, final project (Day 2) |
| `starters/python/` | Day 1 starter (FastAPI), with `TODO` markers for each exercise |
| `starters/agent-python/` | Day 2 starter for the agent (Exercise E and the final project) |
| `starters/mcp-python/` | Day 2 starter for the MCP server (Exercise F) |
| `solutions/` | The finished reference for each starter, plus `python-day2/`, the Day 1 project after Exercise D |
| `tools/mock-claude/` | An offline stand-in for the Claude API with canned answers, for Day 1 emergencies only |
| `requirements.txt` | Every Python package for both days, installed once into one virtual environment |

Working in another language? Do the same exercises in your own framework. The
handouts say what to build, the `shared/` files are the same for everyone, and
the Python code shows one way to do it. You may use Claude Code to
translate the reference into your language.

## Day 1 at a glance

| Step | Session | You build | Handout |
| --- | --- | --- | --- |
| Raw requests | 2 | Nothing yet: send `shared/requests.http` | (in class) |
| Exercise A | 3 | A Claude service: ask, stream, handle errors | `exercises/exercise-a.md` |
| Exercise B | 4 | Email in, typed and validated JSON out | `exercises/exercise-b.md` |
| Exercise C | 5 | The tool-use loop with `lookup_order` | `exercises/exercise-c.md` |
| Lab 1 | 6 | `POST /api/tickets/triage`: A + B + C together | `exercises/lab-1.md` |

## Day 2 at a glance

| Step | Session | You build | Handout |
| --- | --- | --- | --- |
| Exercise D | 1 | With Claude Code: a new endpoint, a refactor and unit tests | `exercises/exercise-d.md` |
| Exercise E | 2 | An agent with custom tools and permissions | `exercises/exercise-e.md` |
| Exercise F | 4 | `supportdesk`, a custom MCP server | `exercises/exercise-f.md` |
| Final project | 6 | A refund workflow: agent + MCP server + rules in code | `exercises/final-project.md` |

## Quick start (Python 3.10 or newer)

Run these once, from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then, for Day 1:

```bash
cd starters/python
cp .env.example .env                        # then paste your API key into .env
python scripts/check.py                     # all three lines must say PASS
uvicorn app.main:app --reload --port 3000   # http://localhost:3000/health
```

Activate the virtual environment in every new terminal (`source .venv/bin/activate`).

## Rules for your API key

- It lives in `.env` only. `.env` is in `.gitignore`. Never commit it or paste it in chat.
- Do not set `ANTHROPIC_API_KEY` globally in your shell profile. Claude Code would
  then bill your API credits instead of your Team plan.
- Revoke the key in the Console after the course.
