"""EXERCISE A: the Claude service.

The only module that talks to Claude. Routes call these functions and never
use the SDK directly, so keys, models, retries and logging live in one place.
"""
from collections.abc import Iterator

import anthropic
from anthropic.types import Message

from app import config

# The SDK adds the auth and version headers, and retries 429, 5xx and
# connection errors with backoff (2 retries by default). Created once, reused.
claude = anthropic.Anthropic(api_key=config.API_KEY, max_retries=3, timeout=60.0)

SYSTEM_PROMPT = (
    "You are the support assistant for SupportDesk, an online electronics shop. "
    "Be concise and polite. If you do not know something, say so."
)


def text_of(message: Message) -> str:
    """A response can hold several content blocks (text, thinking, tool_use). Keep only the text."""
    return "".join(block.text for block in message.content if block.type == "text")


def log_usage(label: str, message: Message) -> None:
    """Log what every production system needs: request id, model, tokens. Never log the key."""
    print(
        f"[claude] {label} request_id={message._request_id or '-'} model={message.model} "
        f"in={message.usage.input_tokens} out={message.usage.output_tokens} stop={message.stop_reason}",
        flush=True,
    )


def ask(question: str) -> dict:
    """A1: one question in, one answer out."""
    # TODO A1:
    #   1. Call claude.messages.create(...) with: model=config.MODEL, max_tokens=1024,
    #      system=SYSTEM_PROMPT and one user message holding the question.
    #   2. Call log_usage("ask", message).
    #   3. Return {"reply": text_of(message), "usage": message.usage.model_dump(exclude_none=True)}.
    raise NotImplementedError("TODO A1: implement ask()")


def ask_stream(question: str) -> Iterator[str]:
    """A2: stream the answer. Yields each piece of text as it arrives."""
    # TODO A2:
    #   1. Open a stream with the same parameters as A1:
    #        with claude.messages.stream(model=..., max_tokens=..., system=..., messages=[...]) as stream:
    #   2. Inside the with block: for text in stream.text_stream: yield text
    #   3. Then log_usage("ask_stream", stream.get_final_message()).
    raise NotImplementedError("TODO A2: implement ask_stream()")
    yield  # makes this function a generator


def to_http_error(err: Exception) -> tuple[int, dict]:
    """A3: turn any Claude failure into a safe HTTP answer for OUR callers."""
    # TODO A3:
    #   If err is an anthropic.APIError: read getattr(err, "status_code", None) and
    #   getattr(err, "request_id", None), log them, then return 502 and a body like:
    #     {"error": "claude_unavailable", "message": "...",
    #      "upstream_status": status, "request_id": request_id}
    #   Never put the API key or the raw upstream error text in the body.
    print(f"[app] unexpected error {err!r}", flush=True)
    return 500, {"error": "internal_error", "message": "Unexpected server error."}
