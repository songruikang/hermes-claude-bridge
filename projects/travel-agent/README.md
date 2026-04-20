# Travel Agent MVP

A local demo for weekend-trip discovery with a minimal web UI.

## Run

```bash
cd travel-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Scope

- Mock flight scouting
- Candidate ranking
- Return tradeoff analysis
- Itinerary planning
- Minimal HTML UI
