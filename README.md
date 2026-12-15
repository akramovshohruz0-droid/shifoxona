# 🏥 Shifoxona bemorlarini ro'yxatga olish tizimi

Mustaqil ta'lim, **6-variant**. Monolit Flask ilova + «Qabul eslatmalari» modulining mikroservis/serverless varianti.

## Papka tuzilmasi
```
shifoxona/
├── monolith/            # Asosiy monolit ilova (Flask + SQLAlchemy), Dockerfile, testlar
├── reminder-service/    # Ajratilgan mikroservis (Flask) + lambda_function.py (Serverless)
├── benchmark/           # Javob vaqtini taqqoslash skripti
├── docs/                # Arxitektura, IaaS/PaaS/SaaS, bulutga deploy, hisobot rejasi
├── .github/workflows/   # CI/CD (GitHub Actions)
├── .vscode/             # VS Code: F5 bilan ishga tushirish, tasklar
├── docker-compose.yml   # Lokal: db + monolit + mikroservis
└── docker-compose.prod.yml  # Server uchun
```

## 1. VS Code'da ishga tushirish (Docker'siz)
1. Papkani VS Code'da oching: `File → Open Folder → shifoxona`
2. Terminalda: `setup.bat` (Windows) yoki `./setup.sh` (Linux/macOS)
3. `Ctrl+Shift+P` → **Python: Select Interpreter** → `.venv`
4. `F5` → **Hammasi (monolit + mikroservis)** tanlang
5. Brauzer: http://localhost:5000 (demo ma'lumotlar avtomatik qo'shiladi), «Eslatmalar» bo'limida rejim «mikroservis (REST API)» ko'rinadi.

Faqat monolit (eski holat): F5 → **Monolit (5000)** — rejim «monolit (ichki modul)».

## 2. Docker bilan
```bash
cp .env.example .env
docker compose up --build                       # monolit :5000 + mikroservis :5001 + PostgreSQL
docker compose --profile compare up --build     # + eski monolit :5002 (taqqoslash uchun)
```

## 3. Testlar
```bash
cd monolith && python -m pytest tests -q
cd ../reminder-service && python -m pytest tests -q
```

## 4. Taqqoslash (javob vaqti, resurs)
```bash
python benchmark/benchmark.py http://localhost:5002 http://localhost:5000 -n 200
docker stats --no-stream
```

## 5. GitHub + CI/CD
```bash
git init && git add . && git commit -m "Shifoxona loyihasi"
git branch -M main
git remote add origin https://github.com/<login>/shifoxona.git
git push -u origin main
```
`push` dan so'ng **Actions** yorlig'ida: test → Docker build (GHCR ga push) → SSH deploy.
Deploy uchun Secrets: `SERVER_HOST`, `SERVER_USER`, `SERVER_SSH_KEY` (`docs/DEPLOY_BULUT.md`).

## API
| Servis | Endpoint | Tavsif |
|---|---|---|
| Monolit | `GET /health`, `/api/stats`, `/api/reminders?hours=48` | Holat, statistika, eslatmalar |
| Mikroservis | `POST /api/reminders`, `POST /api/reminders/batch`, `GET /health` | Eslatma yaratish (`X-API-Key`) |

Muhit o'zgaruvchilari: `DATABASE_URL`, `SECRET_KEY`, `REMINDER_SERVICE_URL`, `REMINDER_API_KEY`, `SEED_DEMO`.
