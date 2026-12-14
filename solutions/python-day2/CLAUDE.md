# SupportDesk

FastAPI service that triages customer support emails with the Claude API.

## Commands

- `uvicorn app.main:app --reload --port 3000`: start the server on http://localhost:3000
- `python -m pytest`: unit tests. Must pass before you say a task is done.

## Rules

- Only `app/claude_service.py` and `app/tools.py` may import `anthropic`. Routes call service functions.
- Unit tests must not call the Claude API or need an API key. Test pure modules (`validation.py`, `orders.py`).
- Never read, print or edit `.env`. Never write an API key into code, tests or logs.
- JSON schemas, the tool definition and sample data live in `../../shared/`. Load them; do not copy them into code.
- Model output is untrusted input: check `stop_reason`, then validate, before using it.
