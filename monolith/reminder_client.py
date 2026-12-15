"""Eslatma xizmatiga murojaat qiluvchi klient.

REMINDER_SERVICE_URL berilgan bo'lsa -> mikroservisga HTTP REST orqali murojaat.
Berilmagan yoki xizmat ishlamasa -> monolit ichidagi legacy modulga qaytadi (fallback).
"""
import os
import time

import requests

import legacy_reminders


def get_reminders(items):
    """Qaytaradi: (reminders, mode, elapsed_ms)."""
    start = time.perf_counter()
    url = os.getenv("REMINDER_SERVICE_URL", "").rstrip("/")
    if url:
        headers = {}
        key = os.getenv("REMINDER_API_KEY")
        if key:
            headers["X-API-Key"] = key
        try:
            resp = requests.post(
                f"{url}/api/reminders/batch",
                json={"appointments": items},
                headers=headers,
                timeout=float(os.getenv("REMINDER_TIMEOUT", "3")),
            )
            resp.raise_for_status()
            data = resp.json()["reminders"]
            return data, "mikroservis (REST API)", _ms(start)
        except (requests.RequestException, KeyError, ValueError):
            data = legacy_reminders.make_batch(items)
            return data, "fallback (xizmat javob bermadi, monolit moduli)", _ms(start)
    return legacy_reminders.make_batch(items), "monolit (ichki modul)", _ms(start)


def _ms(start):
    return round((time.perf_counter() - start) * 1000, 2)
