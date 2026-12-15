"""Serverless variant: AWS Lambda (API Gateway proxy) / Yandex Cloud Function uchun handler.

Bir xil core.py mantig'i Flask o'rniga funksiya sifatida ishlaydi.
Sozlash: Handler = lambda_function.handler, Runtime = Python 3.12
"""
import json

from core import make_batch


def _resp(code, body):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}


def handler(event, context=None):
    try:
        body = json.loads(event.get("body") or "{}")
        items = body["appointments"]
        return _resp(200, {"reminders": make_batch(items)})
    except (KeyError, ValueError, TypeError) as e:
        return _resp(400, {"error": f"Noto'g'ri so'rov: {e}"})
