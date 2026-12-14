# Mock Claude API (offline fallback)

This is **not** Claude. It is a small local server that answers in the real
Messages API shape with canned, keyword-based replies. Use it only when the
room has no internet or a key stops working, so the labs can continue.

```bash
python tools/mock-claude/server.py          # listens on http://localhost:4010
```

Then add this line to your `.env` and restart your app:

```
ANTHROPIC_BASE_URL=http://localhost:4010
```

Remove the line to go back to the real API. To practise error handling, set
`ANTHROPIC_API_KEY=sk-ant-mock-fail-000000000000` (answers 401) or
`sk-ant-mock-overloaded-0000000` (answers 529).
