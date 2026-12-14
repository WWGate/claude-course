"""Mock Claude API: an OFFLINE FALLBACK for the classroom, not the real thing.

It returns canned, keyword-based answers in the real Messages API shape, so
labs keep working if the internet drops or a trainee's key fails.

    python tools/mock-claude/server.py
    then in your .env:  ANTHROPIC_BASE_URL=http://localhost:4010

Use the key "sk-ant-mock-fail-000000000000" to make it answer 401,
and "sk-ant-mock-overloaded-0000000" to make it answer 529.
Standard library only: no packages needed.
"""
import json
import os
import re
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("MOCK_PORT", "4010"))


def short_id(prefix: str) -> str:
    return prefix + uuid.uuid4().hex[:8]


def text_of_content(content) -> str:
    if isinstance(content, str):
        return content
    return " ".join(block.get("text", "") for block in content or [] if block.get("type") == "text")


def first_user_text(body: dict) -> str:
    first = next((m for m in body.get("messages", []) if m.get("role") == "user"), {})
    return text_of_content(first.get("content"))


def classify(text: str) -> dict:
    t = text.lower()
    match = re.search(r"\b(\d{4})\b", text)
    order_id = match.group(1) if match else None
    category = "other"
    if re.search(r"refund|استرجاع", t):
        category = "refund"
    elif re.search(r"charged|invoice|price|usd", t):
        category = "billing"
    elif re.search(r"arrive|ship|deliver|late", t):
        category = "shipping"
    elif re.search(r"log in|password|email address|account", t):
        category = "account"
    elif re.search(r"work|broken|ports", t):
        category = "technical"
    priority = "medium"
    if re.search(r"!!|today|second time|as soon as possible", t):
        priority = "high"
    if re.search(r"fantastic|do you ship", t):
        priority = "low"
    name = re.search(r"(?:this is|[-.]\s*|regards,\s*|thanks,\s*)([A-Z][a-z]+(?: [A-Z][a-z]+)?)\.?\s*$", text) or re.search(
        r"this is ([A-Z][a-z]+ [A-Z][a-z]+)", text
    )
    return {
        "category": category,
        "priority": priority,
        "customer_name": name.group(1) if name else "Unknown",
        "order_id": order_id,
        "summary": f"Customer needs help with a {category} issue.",
    }


def build_message(body: dict) -> dict:
    base = {
        "id": short_id("msg_mock_"), "type": "message", "role": "assistant",
        "model": body.get("model"), "stop_sequence": None,
        "usage": {"input_tokens": 120, "output_tokens": 40},
    }
    last = body["messages"][-1]
    last_content = last.get("content") if last.get("role") == "user" else ""
    tool_result = next((b for b in last_content if b.get("type") == "tool_result"), None) if isinstance(last_content, list) else None
    question = first_user_text(body)
    schema_props = (((body.get("output_config") or {}).get("format") or {}).get("schema") or {}).get("properties")

    if not tool_result and body.get("tools") and re.search(r"\b\d{4}\b", question):
        order_id = re.search(r"\b(\d{4})\b", question).group(1)
        return {**base, "stop_reason": "tool_use", "content": [
            {"type": "text", "text": "I'll look up that order."},
            {"type": "tool_use", "id": short_id("toolu_mock_"), "name": body["tools"][0]["name"], "input": {"order_id": order_id}},
        ]}
    if schema_props:
        data = classify(question)
        if "order_status" in schema_props:
            order = None
            if tool_result and not tool_result.get("is_error"):
                try:
                    order = json.loads(tool_result["content"])
                except (TypeError, ValueError):
                    order = None
            data["order_status"] = order["status"] if order else None
            data["suggested_reply"] = (
                f"Hello {data['customer_name']}, your order {order['order_id']} is {order['status']}. "
                f"Expected delivery: {order.get('estimated_delivery') or 'not available'}."
                if order else
                f"Hello {data['customer_name']}, thank you for contacting SupportDesk. We are looking into your request."
            )
        return {**base, "stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(data)}]}
    if tool_result:
        prefix = "I could not find that order: " if tool_result.get("is_error") else "Here is what I found: "
        return {**base, "stop_reason": "end_turn", "content": [{"type": "text", "text": prefix + str(tool_result["content"])}]}
    return {**base, "stop_reason": "end_turn", "content": [{"type": "text", "text": "This is a canned answer from the mock Claude server. Connect to the real API for real answers."}]}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"  # the connection closes after each response, which ends a stream cleanly

    def log_message(self, fmt, *args):
        print(f"[mock] {self.command} {self.path} -> {args[1] if len(args) > 1 else ''}", flush=True)

    def send_json(self, status: int, payload: dict, request_id: str) -> None:
        raw = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", request_id)
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def send_error_json(self, status: int, error_type: str, message: str) -> None:
        request_id = short_id("req_mock_")
        self.send_json(status, {"type": "error", "error": {"type": error_type, "message": message}, "request_id": request_id}, request_id)

    def do_GET(self):
        self.send_error_json(404, "not_found_error", "Not found.")

    def do_POST(self):
        if not self.path.startswith("/v1/messages"):
            return self.send_error_json(404, "not_found_error", "Not found.")
        raw = self.rfile.read(int(self.headers.get("content-length", 0) or 0))
        key = self.headers.get("x-api-key") or self.headers.get("authorization", "").replace("Bearer ", "")
        if not key or "mock-fail" in key:
            return self.send_error_json(401, "authentication_error", "invalid x-api-key")
        if "mock-overloaded" in key:
            return self.send_error_json(529, "overloaded_error", "Overloaded")
        try:
            body = json.loads(raw)
        except ValueError:
            return self.send_error_json(400, "invalid_request_error", "Body is not valid JSON.")
        if not body.get("max_tokens"):
            return self.send_error_json(400, "invalid_request_error", "max_tokens: Field required")
        if not body.get("messages"):
            return self.send_error_json(400, "invalid_request_error", "messages: Field required")

        message = build_message(body)
        request_id = short_id("req_mock_")
        if not body.get("stream"):
            return self.send_json(200, message, request_id)

        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("cache-control", "no-cache")
        self.send_header("request-id", request_id)
        self.end_headers()

        def send(event: str, data: dict) -> None:
            self.wfile.write(f"event: {event}\ndata: {json.dumps({'type': event, **data})}\n\n".encode())
            self.wfile.flush()

        text = next((b["text"] for b in message["content"] if b["type"] == "text"), "")
        send("message_start", {"message": {**message, "content": [], "stop_reason": None, "usage": {"input_tokens": 120, "output_tokens": 1}}})
        send("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}})
        for word in re.split(r"(?<= )", text):
            if word:
                send("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": word}})
                time.sleep(0.04)
        send("content_block_stop", {"index": 0})
        send("message_delta", {"delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 40}})
        send("message_stop", {})


if __name__ == "__main__":
    print(f"Mock Claude API on http://localhost:{PORT} (canned answers, offline fallback only)", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
