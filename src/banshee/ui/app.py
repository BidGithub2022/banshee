"""Web UI: serves the page and a JSON scoring API.

Message text is never logged or stored. Errors always use {"error": "..."}.
"""
import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from banshee.adapters.validate import MAX_MESSAGE_CHARS, InputError, sanitize_message
from banshee.scoring import ScoreResult, score_message

STATIC_DIR = Path(__file__).parent / "static"
# A JSON-escaped char can take up to 6 bytes (\uXXXX); allow some envelope too.
MAX_BODY_BYTES = MAX_MESSAGE_CHARS * 6 + 1024

app = FastAPI(title="Banshee", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def _error(status: int, message: str) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status)


def _to_payload(result: ScoreResult) -> dict:
    return {
        "score": result.score,
        "signals": [
            {"stage": s.stage.value, "matched_text": s.matched_text, "weight": s.weight}
            for s in result.signals
        ],
        "reason": result.reason,
    }


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/score")
async def score(request: Request) -> JSONResponse:
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_BODY_BYTES:
        return _error(413, "Message is too large.")

    body = b""
    async for chunk in request.stream():
        body += chunk
        if len(body) > MAX_BODY_BYTES:
            return _error(413, "Message is too large.")

    try:
        data = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return _error(422, 'Send JSON like {"message": "text"}.')
    if not isinstance(data, dict) or not isinstance(data.get("message"), str):
        return _error(422, 'Send JSON like {"message": "text"}.')

    try:
        text = sanitize_message(data["message"])
    except InputError as error:
        return _error(400, str(error))
    return JSONResponse(_to_payload(score_message(text)))
