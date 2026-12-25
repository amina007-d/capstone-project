"""End-to-end through the REST API with the NER model switched off."""
import os

os.environ["PII_NER"] = "off"

from fastapi.testclient import TestClient  # noqa: E402

from src.gateway import api  # noqa: E402
from tests.test_recognizers import VALID_IIN  # noqa: E402

client = TestClient(api.app)


def test_anonymize_then_restore():
    original = f"Нұрланға хат жаз: ИИН {VALID_IIN}, тел. +7 701 234 56 78."
    r = client.post("/anonymize", json={"text": original})
    assert r.status_code == 200
    body = r.json()
    assert VALID_IIN not in body["text"] and "+7 701" not in body["text"]
    ai_answer = body["text"].replace("хат жаз", "Құрметті")  # a fake AI response with the placeholders
    r2 = client.post("/restore", json={"session_id": body["session_id"], "text": ai_answer})
    assert r2.status_code == 200
    assert VALID_IIN in r2.json()["text"] and "Нұрланға" in r2.json()["text"]


def test_unknown_session_is_404():
    assert client.post("/restore", json={"session_id": "nope", "text": "x"}).status_code == 404


def test_fail_closed_when_detection_breaks(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("model crashed")
    monkeypatch.setattr(api, "detect", boom)
    assert client.post("/anonymize", json={"text": "Айгерімге жаз"}).status_code == 503


def test_original_values_not_in_logs(caplog):
    caplog.set_level("INFO", logger="gateway")
    client.post("/anonymize", json={"text": f"ИИН {VALID_IIN}"})
    assert VALID_IIN not in caplog.text
