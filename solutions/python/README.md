# SupportDesk reference solution (Python, FastAPI)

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

Every exercise is finished here. Other commands:

```bash
python scripts/exercise_b.py                # classifies the 10 sample tickets
```
