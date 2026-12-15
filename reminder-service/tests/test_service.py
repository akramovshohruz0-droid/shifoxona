import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import lambda_function  # noqa: E402
from app import create_app  # noqa: E402


def item(hours=3):
    t = datetime.now() + timedelta(hours=hours)
    return {"id": 1, "patient_name": "Aliyev Jasur", "doctor_name": "Karimov Aziz",
            "specialty": "Terapevt", "appointment_time": t.isoformat(timespec="minutes")}


def test_health():
    assert create_app().test_client().get("/health").get_json()["status"] == "ok"


def test_batch_ok():
    c = create_app().test_client()
    r = c.post("/api/reminders/batch", json={"appointments": [item(1), item(30)]})
    data = r.get_json()["reminders"]
    assert r.status_code == 200 and data[0]["urgency"] == "shoshilinch" and data[1]["urgency"] == "oddiy"
    assert "Aliyev Jasur" in data[0]["message"]


def test_single_and_validation():
    c = create_app().test_client()
    assert c.post("/api/reminders", json=item()).status_code == 200
    assert c.post("/api/reminders", json={"id": 1}).status_code == 400
    assert c.post("/api/reminders/batch", json={}).status_code == 400
    bad = item(); bad["appointment_time"] = "kecha"
    assert c.post("/api/reminders", json=bad).status_code == 400


def test_api_key(monkeypatch):
    monkeypatch.setenv("REMINDER_API_KEY", "secret")
    c = create_app().test_client()
    assert c.post("/api/reminders", json=item()).status_code == 401
    assert c.post("/api/reminders", json=item(), headers={"X-API-Key": "secret"}).status_code == 200
    assert c.get("/health").status_code == 200


def test_lambda_handler():
    ev = {"body": json.dumps({"appointments": [item()]})}
    r = lambda_function.handler(ev)
    assert r["statusCode"] == 200 and json.loads(r["body"])["reminders"]
    assert lambda_function.handler({"body": "{}"})["statusCode"] == 400
