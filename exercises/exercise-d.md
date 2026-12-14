# Exercise D: Claude Code on your Day 1 project

**Day 2, Session 1, about 25 minutes hands-on.**

## Goal

Use Claude Code to understand, extend, refactor and test the project you built
yesterday, reviewing every change before you accept it.

## Before you start

```bash
cd starters/python              # or your own Day 1 project folder
git init && git add -A && git commit -m "Day 1"    # a clean commit you can return to
claude                           # sign in with your Claude Pro account
```

Did not finish Day 1? Copy `solutions/python` and work there.

## Tasks

Type each prompt into Claude Code. Read what it proposes before you approve.

| Step | Prompt to give Claude Code | Check |
| --- | --- | --- |
| D1 Explore | `Explain this project: what does each file in app do, and which files call the Claude API?` | The answer names the service file and the routes |
| D2 Memory | `/init` then edit `CLAUDE.md` down to commands and rules Claude cannot work out from the code | Under 25 lines; includes your test command |
| D3 Endpoint | `Add GET /api/orders/{order_id} that returns the order from shared/orders.json. 404 when it does not exist, 400 when the id is not digits. No Claude call.` | `curl localhost:3000/api/orders/1042` returns the order; `/9999` returns 404 |
| D4 Refactor | `Move parse_triage and its types into a module with no SDK or config import, and lookup_order into another, so both can be unit-tested without an API key. Keep all existing imports working.` | The server starts; the Day 1 curl checks still pass |
| D5 Tests | `Write pytest unit tests for those two modules, run them with python -m pytest, and fix any failures.` | Your test command passes with no API key set |
| D6 Commit | `Show me a summary of what changed, then commit with a descriptive message.` | `git log` shows the commit |

## Rules while you work

1. One task per prompt. Run `/clear` between unrelated tasks.
2. If Claude drifts, press `Esc` and correct it. After two failed corrections, `/clear` and write a better prompt.
3. Give Claude a check to run. "Run the tests and fix failures" beats "write tests".
4. Never approve a change you have not read. `git diff` is your friend.
5. Only use the course project. Do not open company code unless your employer allows it.

## In your stack

The prompts are the same in every language. Replace the details: the test runner
(`npm test`, `dotnet test`, `./gradlew test`) and where the modules live.

## If you are stuck

`solutions/python-day2/` is the project after this exercise: `CLAUDE.md`,
`app/validation.py`, `app/orders.py`, two test files with 10 tests, and the new route. Your result
will differ in detail, and that is fine if the checks pass.
