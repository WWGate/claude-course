# SupportDesk reference solution after Exercise D (Python, FastAPI)

Requires Python 3.10 or newer. Use the course virtual environment from the
repository root (`pip install -r requirements.txt`, see the main README).

```bash
cp .env.example .env                        # paste your API key
python scripts/check.py                     # setup check: send a screenshot to the instructor
uvicorn app.main:app --reload --port 3000   # http://localhost:3000/health, reloads on save
```

## Where things are

| File | Purpose | Exercise |
| --- | --- | --- |
| `app/config.py` | Reads the key and model from `.env` | (done) |
| `app/shared.py` | Loads the files in `/shared` | (done) |
| `app/main.py` | Routes: validate input, call a service, map errors | (done) |
| `app/claude_service.py` | The only module that calls Claude | A |
| `app/triage.py` | Structured output and validation | B |
| `app/tools.py` | `lookup_order` and the tool-use loop | C |
| `app/triage_endpoint.py` | The final endpoint | Lab 1 |
| `app/validation.py`, `app/orders.py` | Pure modules with no SDK import, so they can be tested | D |
| `tests/` | Unit tests for the pure modules | D |
| `CLAUDE.md` | Project rules for Claude Code | D |

Every exercise, including Exercise D, is finished here. `GET /api/orders/{id}` is the endpoint added in Exercise D. Other commands:

```bash
python scripts/exercise_b.py                # classifies the 10 sample tickets
python -m pytest                            # 10 unit tests, no API key needed
```
