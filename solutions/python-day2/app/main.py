"""The HTTP layer. Routes validate input, call a service function, and map
errors. No route talks to Claude directly.

Run:  uvicorn app.main:app --reload --port 3000
"""
import json
import re
from pathlib import Path

from fastapi import Body, FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse

from app import config
from app.orders import lookup_order
from app.claude_service import ask, ask_stream, to_http_error
from app.tools import ask_about_orders
from app.triage import TriageError, classify_ticket
from app.triage_endpoint import triage_ticket

app = FastAPI(title="SupportDesk")
PUBLIC = Path(__file__).resolve().parent.parent / "public"


class BadRequest(Exception):
    pass


def require_text(value, field: str) -> str:
    """Read a required, non-empty string from the request, or answer 400."""
    if isinstance(value, str) and value.strip() and len(value) <= 10_000:
        return value
    raise BadRequest(f'"{field}" must be a non-empty string (max 10,000 characters).')


@app.exception_handler(BadRequest)
@app.exception_handler(RequestValidationError)
def bad_request(_request, err):
    message = str(err) if isinstance(err, BadRequest) else "The request body must be JSON."
    return JSONResponse({"error": "bad_request", "message": message}, status_code=400)


def fail(err: Exception) -> JSONResponse:
    if isinstance(err, TriageError):
        return JSONResponse({"error": "unusable_ai_answer", "message": str(err)}, status_code=422)
    status, body = to_http_error(err)
    return JSONResponse(body, status_code=status)


@app.get("/")
def index():
    return FileResponse(PUBLIC / "index.html")


@app.get("/health")
def health():
    return {"ok": True, "model": config.MODEL}


# Exercise A1: plain question and answer
@app.post("/api/chat")
def chat(body: dict | None = Body(None)):
    message = require_text((body or {}).get("message"), "message")
    try:
        return ask(message)
    except Exception as err:
        return fail(err)


# Exercise A2: streaming with server-sent events
@app.get("/api/chat/stream")
def chat_stream(q: str | None = Query(None)):
    question = require_text(q, "q")

    def events():
        try:
            for text in ask_stream(question):
                yield f"data: {json.dumps(text)}\n\n"
            yield "event: done\ndata: {}\n\n"
        except Exception as err:
            # The 200 status is already sent, so report the failure as an event.
            yield f"event: error\ndata: {json.dumps(to_http_error(err)[1])}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})


# Exercise B: email in, typed JSON out
@app.post("/api/tickets/classify")
def classify(body: dict | None = Body(None)):
    email = require_text((body or {}).get("email"), "email")
    try:
        return classify_ticket(email).model_dump()
    except Exception as err:
        return fail(err)


# Exercise C: question answered with our order data
@app.post("/api/orders/ask")
def orders_ask(body: dict | None = Body(None)):
    question = require_text((body or {}).get("question"), "question")
    try:
        return ask_about_orders(question)
    except Exception as err:
        return fail(err)


# Exercise D: plain order lookup, no AI involved
@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    if not re.fullmatch(r"\d{1,10}", order_id):
        return JSONResponse({"error": "bad_request", "message": "Order id must be digits only."}, status_code=400)
    order = lookup_order(order_id)
    if order is None:
        return JSONResponse({"error": "not_found", "message": f"Order {order_id} was not found."}, status_code=404)
    return order


# Lab 1: the full triage endpoint
@app.post("/api/tickets/triage")
def triage(body: dict | None = Body(None)):
    email = require_text((body or {}).get("email"), "email")
    try:
        return triage_ticket(email)
    except Exception as err:
        return fail(err)
