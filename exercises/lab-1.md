# Lab 1: the triage endpoint

**Session 6, 30 minutes. This is the Day 1 deliverable.**

## Goal

`POST /api/tickets/triage` takes a customer email and returns one JSON object:
the classification, the order looked up from your data, and a suggested reply.
It combines the service (A), structured output (B) and tool use (C).

## Build

Implement `triage_ticket(email)` (reference: `app/triage_endpoint.py`):

1. Run your tool-use loop from Exercise C, and add `output_config` with
   `shared/triage-response.schema.json`. Tools and structured output work in
   the same request: Claude calls `lookup_order` first, then answers in JSON.
2. Check `stop_reason` for `refusal` and `max_tokens`.
3. Parse and validate the final text, as in Exercise B.
4. Take the order from **your own tool call log**, not from Claude's text.
   Facts come from your system.
5. Return the triage fields plus `order_status`, `suggested_reply` and `order`.

## Done when

```bash
# 1. Order found: order_status is "shipped" and order holds the real record
curl -s -X POST http://localhost:3000/api/tickets/triage \
  -H "content-type: application/json" \
  -d '{"email":"Hi, this is Lina Haddad. Order 1042 says shipped but when does it arrive?"}'

# 2. No order mentioned: order_id, order_status and order are null
curl -s -X POST http://localhost:3000/api/tickets/triage \
  -H "content-type: application/json" \
  -d '{"email":"Do you ship to Aqaba? Thanks, Dana"}'

# 3. Bad input: HTTP 400
curl -s -i -X POST http://localhost:3000/api/tickets/triage \
  -H "content-type: application/json" -d '{}'

# 4. Claude unavailable: put a wrong key in .env and restart.
#    HTTP 502 with "error": "claude_unavailable" and a request_id. No stack trace, no key.
```

Checklist before you call it done:

- [ ] All four checks above pass
- [ ] Your log shows the request id and token counts for each Claude call
- [ ] The Arabic ticket (T-007 in `shared/tickets.json`) gets an Arabic suggested reply
- [ ] The API key appears nowhere in your code or logs

## Stretch goals

- Add a second tool, `create_ticket`, that appends to an in-memory list.
- Return `usage` totals for the whole request so callers can track cost.
- Add a unit test for `parse_triage` with one valid and three invalid inputs.

## If you are stuck

Copy `solutions/python/app/triage_endpoint.py` over your file.
