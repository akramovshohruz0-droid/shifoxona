import os
import sys
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import reminder_client  # noqa: E402
from app import create_app  # noqa: E402
from models import Appointment, Department, Doctor, Patient, db  # noqa: E402


@pytest.fixture
def app(monkeypatch):
    monkeypatch.delenv("REMINDER_SERVICE_URL", raising=False)
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        dep = Department(name="Terapiya")
        db.session.add(dep)
        db.session.flush()
        doc = Doctor(full_name="Karimov Aziz", specialty="Terapevt", department_id=dep.id)
        pat = Patient(full_name="Aliyev Jasur", birth_date=datetime(1990, 1, 1).date(),
                      phone="+998901234567")
        db.session.add_all([doc, pat])
        db.session.commit()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def _appt_form(hours=3, status="kutilmoqda"):
    t = (datetime.now() + timedelta(hours=hours)).replace(second=0, microsecond=0)
    return {"patient_id": "1", "doctor_id": "1",
            "appointment_time": t.strftime("%Y-%m-%dT%H:%M"),
            "reason": "Ko'rik", "status": status}


def test_pages_open(client):
    for url in ["/", "/patients/", "/doctors/", "/departments/", "/appointments/", "/reminders", "/health"]:
        assert client.get(url).status_code == 200


def test_unknown_resource_404(client):
    assert client.get("/nomalum/").status_code == 404


def test_patient_crud_and_search(client, app):
    r = client.post("/patients/new", data={"full_name": "Nazarova Malika", "birth_date": "1985-11-02",
                                           "phone": "+998945551122", "address": "Samarqand"})
    assert r.status_code == 302
    assert b"Nazarova" in client.get("/patients/?q=Nazarova").data
    assert b"Nazarova" not in client.get("/patients/?q=Aliyev").data
    client.post("/patients/2/edit", data={"full_name": "Nazarova M.", "birth_date": "1985-11-02",
                                          "phone": "+998945551122"})
    assert b"Nazarova M." in client.get("/patients/").data
    client.post("/patients/2/delete")
    with app.app_context():
        assert db.session.get(Patient, 2) is None


def test_validation(client):
    r = client.post("/patients/new", data={"full_name": "", "birth_date": "xxx", "phone": "abc"})
    assert r.status_code == 200 and b"shart" in r.data and b"noto" in r.data


def test_appointment_conflict(client):
    form = _appt_form()
    assert client.post("/appointments/new", data=form).status_code == 302
    r = client.post("/appointments/new", data=form)
    assert r.status_code == 200 and b"boshqa qabuli bor" in r.data


def test_department_delete_blocked(client, app):
    client.post("/departments/1/delete")
    with app.app_context():
        assert db.session.get(Department, 1) is not None


def test_cascade_delete(client, app):
    client.post("/appointments/new", data=_appt_form())
    client.post("/patients/1/delete")
    with app.app_context():
        assert Appointment.query.count() == 0


def test_reminders_local_mode(client):
    client.post("/appointments/new", data=_appt_form(hours=1))
    data = client.get("/api/reminders").get_json()
    assert data["mode"].startswith("monolit")
    assert data["reminders"][0]["urgency"] == "shoshilinch"


def test_reminders_remote_mode(client, monkeypatch):
    client.post("/appointments/new", data=_appt_form(hours=5))
    monkeypatch.setenv("REMINDER_SERVICE_URL", "http://reminder:5001")

    class Resp:
        def raise_for_status(self): pass
        def json(self): return {"reminders": [{"appointment_id": 1, "urgency": "yaqin",
                                               "hours_left": 5, "message": "REMOTE", "remind_at": ""}]}

    monkeypatch.setattr(reminder_client.requests, "post", lambda *a, **k: Resp())
    data = client.get("/api/reminders").get_json()
    assert "mikroservis" in data["mode"] and data["reminders"][0]["message"] == "REMOTE"


def test_reminders_fallback(client, monkeypatch):
    client.post("/appointments/new", data=_appt_form(hours=5))
    monkeypatch.setenv("REMINDER_SERVICE_URL", "http://reminder:5001")

    def boom(*a, **k):
        raise reminder_client.requests.ConnectionError()

    monkeypatch.setattr(reminder_client.requests, "post", boom)
    data = client.get("/api/reminders").get_json()
    assert "fallback" in data["mode"] and len(data["reminders"]) == 1
