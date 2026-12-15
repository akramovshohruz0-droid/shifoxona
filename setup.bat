@echo off
REM Windows: virtual muhit yaratib, kutubxonalarni o'rnatadi
python -m venv .venv
call .venv\Scripts\activate
pip install -r monolith\requirements.txt -r reminder-service\requirements.txt
echo Tayyor. VS Code'da F5 -^> "Hammasi (monolit + mikroservis)"
