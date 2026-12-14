"""Exercise B check: classify all sample tickets and count validation failures.

Run from the project folder:  python scripts/exercise_b.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.shared import TICKETS  # noqa: E402
from app.triage import classify_ticket  # noqa: E402

failures = 0
for ticket in TICKETS:
    try:
        triage = classify_ticket(ticket["email"])
        print(f"{ticket['id']}  {json.dumps(triage.model_dump(), ensure_ascii=False)}")
    except Exception as err:  # report every failure, keep going
        failures += 1
        print(f"{ticket['id']}  FAILED: {err}")
print(f"\n{len(TICKETS) - failures}/{len(TICKETS)} tickets classified with no validation errors.")
sys.exit(0 if failures == 0 else 1)
