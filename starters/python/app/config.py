"""All settings come from the environment (.env in development).

The API key is never written in code and never logged.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Reads .env from the project folder. A variable already set in your shell wins,
# so do not export ANTHROPIC_API_KEY globally.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _required(name: str) -> str:
    value = os.environ.get(name, "")
    if not value or "your-key-here" in value:
        raise RuntimeError(f"Missing {name}. Copy .env.example to .env and paste your API key.")
    return value


API_KEY = _required("ANTHROPIC_API_KEY")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
