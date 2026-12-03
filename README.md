# Banshee

> The wail before the wire transfer.

Banshee warns you when a message looks like a scam. It scores impersonation, urgency and payment pressure, then explains why. Built with Kiro for Kiroween 2026.

Category: _TBD (Frankenstein or Costume Contest)_.

## Status

Scoring core, command-line tool and web UI work. Work started after Oct 30, 2026. See `.kiro/specs/` for the plan.

## Setup

Python 3.9+.

```
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e '.[dev,ui]'
pytest
```

## Usage
```
banshee "Your account will be suspended. Pay with a gift card within 24 hours."
echo "Hello, lunch tomorrow?" | banshee
```
Output shows a score from 0 to 10, the signals that raised it, and a plain-language reason. Messages over 10,000 characters are rejected.

### Web UI
```
uvicorn banshee.ui.app:app
```
Open http://127.0.0.1:8000. The page posts to `POST /api/score` with `{"message": "..."}`. Message text is not logged or stored.

## Limits
Banshee matches English phrases against a fixed rule list. It will miss new wording and can flag honest messages. Treat the score as an estimate, not a verdict.

## License

MIT. See [LICENSE](LICENSE).
