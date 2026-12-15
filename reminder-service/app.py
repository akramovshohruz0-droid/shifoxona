import os

from flask import Flask, jsonify, request

from core import make_batch, make_reminder

REQUIRED = ("id", "patient_name", "doctor_name", "specialty", "appointment_time")


def _validate(item):
    if not isinstance(item, dict):
        return "Element obyekt bo'lishi kerak"
    missing = [k for k in REQUIRED if k not in item]
    if missing:
        return f"Yetishmayotgan maydonlar: {', '.join(missing)}"
    try:
        from datetime import datetime
        datetime.fromisoformat(item["appointment_time"])
    except (ValueError, TypeError):
        return "appointment_time ISO formatda bo'lishi kerak (YYYY-MM-DDTHH:MM)"
    return None


def create_app():
    app = Flask(__name__)

    @app.before_request
    def check_key():
        key = os.getenv("REMINDER_API_KEY")
        if key and request.path.startswith("/api/") and request.headers.get("X-API-Key") != key:
            return jsonify(error="Ruxsat yo'q (X-API-Key noto'g'ri)"), 401

    @app.get("/health")
    def health():
        return jsonify(status="ok", service="reminder-service")

    @app.post("/api/reminders")
    def one():
        item = request.get_json(silent=True)
        err = _validate(item)
        if err:
            return jsonify(error=err), 400
        return jsonify(make_reminder(item))

    @app.post("/api/reminders/batch")
    def batch():
        body = request.get_json(silent=True) or {}
        items = body.get("appointments")
        if not isinstance(items, list):
            return jsonify(error="'appointments' ro'yxati kerak"), 400
        for i in items:
            err = _validate(i)
            if err:
                return jsonify(error=err), 400
        return jsonify(reminders=make_batch(items))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5001")))
