"""Setup check: run `python scripts/check.py` before Day 1 and send a screenshot."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
results: list[tuple[str, bool, str]] = []

results.append(("Python 3.10 or newer", sys.version_info >= (3, 10), sys.version.split()[0]))

key = os.environ.get("ANTHROPIC_API_KEY", "")
key_ok = len(key) > 20 and "your-key-here" not in key
results.append(("API key found in .env", key_ok, "found (hidden)" if key_ok else "missing: copy .env.example to .env"))

if key_ok:
    import anthropic

    model = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
    try:
        client = anthropic.Anthropic(api_key=key, max_retries=1, timeout=30.0)
        message = client.messages.create(
            model=model, max_tokens=50, messages=[{"role": "user", "content": "Reply with the single word: ready"}]
        )
        results.append(("Claude API call works", True, f"{model}, {message.usage.input_tokens}+{message.usage.output_tokens} tokens"))
    except anthropic.APIError as err:
        results.append(("Claude API call works", False, f"{getattr(err, 'status_code', 'network')}: {err.message}"))

print("\nSupportDesk setup check\n")
for name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name}  ({detail})")
all_ok = len(results) == 3 and all(ok for _, ok, _ in results)
print("\nAll checks passed. You are ready for Day 1.\n" if all_ok else "\nSome checks failed. Fix them before Day 1.\n")
sys.exit(0 if all_ok else 1)
