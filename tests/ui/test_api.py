import pytest
from fastapi.testclient import TestClient

from banshee.adapters.validate import MAX_MESSAGE_CHARS
from banshee.ui.app import STATIC_DIR, app

client = TestClient(app)


def post(message):
    return client.post("/api/score", json={"message": message})


def test_valid_message():
    response = post("Send a gift card within 24 hours")
    assert response.status_code == 200
    body = response.json()
    assert body["score"] == 6
    assert {s["stage"] for s in body["signals"]} == {"urgency", "payment"}
    assert set(body["signals"][0]) == {"stage", "matched_text", "weight"}
    assert "can be wrong" in body["reason"]


def test_empty_message_scores_zero():
    body = post("").json()
    assert body["score"] == 0 and body["signals"] == []
    assert "No common scam signals" in body["reason"]


@pytest.mark.parametrize("payload", [{}, {"message": 5}, {"message": None}, {"message": ["x"]}, [1], "text"])
def test_wrong_shape_is_422(payload):
    response = client.post("/api/score", json=payload)
    assert response.status_code == 422
    assert set(response.json()) == {"error"}


def test_invalid_json_is_422():
    response = client.post("/api/score", content=b"{nope", headers={"content-type": "application/json"})
    assert response.status_code == 422
    assert set(response.json()) == {"error"}


def test_too_long_is_400_with_plain_error():
    response = post("a" * (MAX_MESSAGE_CHARS + 1))
    assert response.status_code == 400
    assert "too long" in response.json()["error"]


def test_huge_body_is_413():
    response = client.post("/api/score", content=b"x" * 200_000, headers={"content-type": "application/json"})
    assert response.status_code == 413
    assert set(response.json()) == {"error"}


def test_control_characters_are_stripped_before_scoring():
    # NUL is removed, leaving "gift card".
    assert post("gift\x00 card").json()["score"] == 4


def test_deterministic():
    assert post("IRS: pay by bitcoin now").json() == post("IRS: pay by bitcoin now").json()


def test_html_message_is_returned_as_plain_data():
    response = post("<script>alert(1)</script> send a gift card")
    assert response.headers["content-type"].startswith("application/json")
    assert response.json()["score"] == 4


def test_page_served_with_labeled_controls():
    response = client.get("/")
    assert response.status_code == 200
    html = response.text
    assert '<label for="message">' in html
    assert 'id="message"' in html
    assert '<button type="submit"' in html
    assert 'aria-live="polite"' in html
    assert 'role="alert"' in html
    assert "estimate" in html and "can be wrong" in html


def test_static_assets_served():
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200


def test_app_js_never_uses_html_injection():
    js = (STATIC_DIR / "app.js").read_text()
    for banned in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
        assert banned not in js


def test_security_headers():
    headers = client.get("/").headers
    assert "default-src 'self'" in headers["content-security-policy"]
    assert headers["x-content-type-options"] == "nosniff"


def test_no_docs_endpoints_exposed():
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_sender_from_reported_number(demo_db):
    body = client.post("/api/score", json={"message": "Call me back", "sender": "+1 202 555 0143"}).json()
    assert body["score"] == 4
    assert body["signals"][0]["stage"] == "reputation"


def test_sender_null_or_missing_is_fine(demo_db):
    assert client.post("/api/score", json={"message": "hi", "sender": None}).status_code == 200
    assert client.post("/api/score", json={"message": "hi"}).status_code == 200


def test_sender_wrong_type_is_422():
    response = client.post("/api/score", json={"message": "hi", "sender": 12025550143})
    assert response.status_code == 422
    assert set(response.json()) == {"error"}


def test_invalid_sender_is_400():
    response = client.post("/api/score", json={"message": "hi", "sender": "call me"})
    assert response.status_code == 400
    assert "Phone number" in response.json()["error"]


def test_page_has_optional_sender_field():
    html = client.get("/").text
    assert '<label for="sender">' in html and 'id="sender"' in html and 'type="tel"' in html
