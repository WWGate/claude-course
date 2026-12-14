# Exercise A: the Claude service

**Session 3, about 25 minutes of coding.**

## Goal

One module in your app is the only place that talks to Claude. Routes call it;
they never call the SDK themselves. That gives you one place for the key, the
model name, retries, logging and error handling.

## Build

| Step | What | Reference (`app/claude_service.py`) |
| --- | --- | --- |
| A1 | `ask(question)`: send one user message with a system prompt, return the reply text and token usage | `ask` |
| A2 | `ask_stream(question)`: same request, streamed; yield every piece of text as it arrives | `ask_stream` |
| A3 | `to_http_error(err)`: turn a Claude failure into a `502` with a safe JSON body and the request id | `to_http_error` |

Rules that apply in every language:

1. Read the key from configuration, never from code.
2. A reply is a list of content blocks. Keep the `text` blocks and ignore the rest.
3. Log the request id, model, input tokens, output tokens and stop reason for every call.
4. Let the SDK retry 429 and 5xx errors. Do not write your own retry loop.
5. Never return the upstream error text or the key to your own callers.

## Done when

```bash
# A1: returns {"reply": "...", "usage": {...}}
curl -s -X POST http://localhost:3000/api/chat \
  -H "content-type: application/json" \
  -d '{"message":"Do you ship to Aqaba?"}'

# A2: text arrives piece by piece (or open http://localhost:3000 in a browser)
curl -N "http://localhost:3000/api/chat/stream?q=Give%20me%20three%20tips%20for%20angry%20customers"

# A3: put a wrong key in .env, restart, repeat the first command.
#     You must get HTTP 502 and a body with "error": "claude_unavailable".
```

## In your stack

| Stack | Install the official SDK | Notes |
| --- | --- | --- |
| Python | `pip install anthropic` | Already in `requirements.txt`. `client.messages.create(...)`, `client.messages.stream(...)` |
| TypeScript | `npm install @anthropic-ai/sdk` | `client.messages.create(...)`, `client.messages.stream(...).on("text", ...)` |
| C# / .NET | `dotnet add package Anthropic` | Register one client in dependency injection |
| Java | Add `com.anthropic:anthropic-java` to Gradle or Maven | One client bean, reused |

Other languages: see the SDK list at <https://platform.claude.com/docs/en/cli-sdks-libraries/overview>,
or send the same JSON as `shared/requests.http` with your HTTP client.

## If you are stuck

Copy `solutions/python/app/claude_service.py` over your file and continue.
