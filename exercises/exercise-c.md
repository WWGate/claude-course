# Exercise C: tool use

**Session 5, about 20 minutes of coding.**

## Goal

Let Claude answer "Where is order 1042?" from your own order data. Claude does
not run anything. It asks for a tool call, your code runs it, and you send the
result back.

## The loop

1. Send the request with the `tools` array from `shared/tools.json`.
2. If `stop_reason` is `tool_use`: Claude's reply contains one or more
   `tool_use` blocks, each with an `id`, a `name` and an `input`.
3. Append Claude's whole reply to the conversation, unchanged.
4. Run each requested tool in your own code.
5. Append one `user` message holding a `tool_result` block per call, each with
   the matching `tool_use_id`.
6. Send again. Repeat until `stop_reason` is no longer `tool_use`.

## Build

| Step | What | Reference (`app/tools.py`) |
| --- | --- | --- |
| C1 | `lookup_order(order_id)`: plain code that finds an order in `shared/orders.json` | `lookup_order` |
| C2 | `run_tool(name, tool_input)`: route a tool name to your function; unknown names return an error | `run_tool` |
| C3 | The loop above, with a maximum of 5 turns | `run_tool_loop` |

Rules that apply in every language:

1. Only tools you list in code can run. Never execute a name Claude invents.
2. A failed tool is not an exception: return a `tool_result` with `"is_error": true`
   and a short message, and let Claude explain it to the customer.
3. `tool_result` content is a string. Serialize objects to JSON.
4. Always cap the number of turns.

## Done when

```bash
# Answered from the order data, and tool_calls shows lookup_order was called
curl -s -X POST http://localhost:3000/api/orders/ask \
  -H "content-type: application/json" \
  -d '{"question":"Where is order 1042?"}'

# Unknown order: Claude says it was not found, your app does not crash
curl -s -X POST http://localhost:3000/api/orders/ask \
  -H "content-type: application/json" \
  -d '{"question":"Where is order 9999?"}'
```

## If you are stuck

Copy `solutions/python/app/tools.py` over your file and continue.
