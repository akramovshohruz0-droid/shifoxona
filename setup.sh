#!/usr/bin/env bash
# Linux/macOS: virtual muhit yaratib, kutubxonalarni o'rnatadi
set -e
python3 -m venv .venv
. .venv/bin/activate
pip install -r monolith/requirements.txt -r reminder-service/requirements.txt
echo "Tayyor. VS Code'da F5 -> 'Hammasi (monolit + mikroservis)'"
