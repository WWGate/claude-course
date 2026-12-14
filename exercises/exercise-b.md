# Exercise B: structured output

**Session 4, about 20 minutes of coding.**

## Goal

Turn a free-text customer email into a typed object your code can trust:
category, priority, customer name, order number and a one-line summary.

## Build

| Step | What | Reference (`app/triage.py`) |
| --- | --- | --- |
| B1 | A typed model for `TicketTriage` with the five fields in `shared/ticket-triage.schema.json` (a Pydantic model in the reference) | `TicketTriage` |
| B2 | `classify_ticket(email)`: the same call as A1 plus `output_config` holding the shared schema | `classify_ticket` |
| B3 | `parse_triage(raw)`: parse the JSON, check every field, return the typed model | `parse_triage` |

The one new request parameter:

```json
"output_config": {
  "format": { "type": "json_schema", "schema": { ...shared/ticket-triage.schema.json... } }
}
```

Rules that apply in every language:

1. The JSON arrives as text inside a `text` content block. You still parse it.
2. Check `stop_reason` first. `refusal` and `max_tokens` are HTTP 200 responses
   whose text may not match the schema.
3. Compare enum values in lower case. Capitalization is not guaranteed.
4. Schema rules: every object needs `"additionalProperties": false`; list every
   field in `required`; no `minimum`, `maximum`, `minLength` or `maxLength`.

## Done when

```bash
# One email: returns the five fields
curl -s -X POST http://localhost:3000/api/tickets/classify \
  -H "content-type: application/json" \
  -d '{"email":"Order #1045 was supposed to arrive three days ago. Yousef Darwish"}'

# All ten sample tickets, including the Arabic one: must end with 10/10
python scripts/exercise_b.py
```

## In your stack

Deserialize into your language's typed model: a Pydantic model in Python (as in
the reference), an interface or Zod schema in TypeScript, a `record` in C#, a
`record` or POJO in Java. The official SDKs also
have helpers that take your typed model and build the schema for you. Use the
raw schema today so everyone sees the same request.

## If you are stuck

Copy `solutions/python/app/triage.py` over your file and continue.
