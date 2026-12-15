"""Monolit ichidagi ESKI (modernizatsiyagacha) 'Qabul eslatmalari' moduli.

REMINDER_SERVICE_URL berilmasa, monolit shu koddan foydalanadi.
Mantiq reminder-service/core.py bilan bir xil (taqqoslash uchun).
"""
from datetime import datetime, timedelta


def make_reminder(item, now=None):
    now = now or datetime.now()
    t = datetime.fromisoformat(item["appointment_time"])
    hours_left = round((t - now).total_seconds() / 3600, 1)
    if hours_left < 0:
        urgency = "o'tgan"
    elif hours_left <= 2:
        urgency = "shoshilinch"
    elif hours_left <= 24:
        urgency = "yaqin"
    else:
        urgency = "oddiy"
    message = (
        f"Hurmatli {item['patient_name']}, sizning {t:%d.%m.%Y} kuni soat {t:%H:%M} da "
        f"{item['doctor_name']} ({item['specialty']}) qabuliga yozilganligingiz eslatiladi. "
        f"Iltimos, 15 daqiqa oldin keling."
    )
    return {
        "appointment_id": item["id"],
        "remind_at": (t - timedelta(hours=24)).isoformat(timespec="minutes"),
        "hours_left": hours_left,
        "urgency": urgency,
        "message": message,
    }


def make_batch(items, now=None):
    return [make_reminder(i, now) for i in items]
