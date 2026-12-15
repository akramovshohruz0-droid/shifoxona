# Hisobot rejasi (himoya uchun)

Variant: **№6 — Shifoxona bemorlarini ro'yxatga olish**. Modernizatsiya moduli: **Qabul eslatmalari**.

1. Kirish: maqsad, variant, texnologiyalar (Flask, SQLAlchemy, PostgreSQL/SQLite, Docker, GitHub Actions)
2. Monolit ilova: ER-diagramma (departments → doctors → appointments ← patients), funksiyalar, skrinshotlar
3. Bulutga joylashtirish: tanlangan platforma, qadamlar, skrinshotlar, IaaS/PaaS/SaaS taqqoslash (`docs/IaaS_PaaS_SaaS.md`)
4. Docker: Dockerfile izohi, `docker compose up` natijasi
5. CI/CD: `.github/workflows/ci-cd.yml` bosqichlari (test → build → deploy), Actions skrinshoti
6. Mikroservis: arxitektura sxemasi (`docs/ARXITEKTURA.md`), REST API misollari
7. Taqqoslash: `benchmark/benchmark.py` natijalari + `docker stats` (javob vaqti, CPU/RAM) jadvali
8. Xulosa

## ER-diagramma
```mermaid
erDiagram
  DEPARTMENTS ||--o{ DOCTORS : "bo'lim"
  DOCTORS ||--o{ APPOINTMENTS : "qabul qiladi"
  PATIENTS ||--o{ APPOINTMENTS : "yoziladi"
  DEPARTMENTS { int id PK  string name }
  DOCTORS { int id PK  string full_name  string specialty  int department_id FK }
  PATIENTS { int id PK  string full_name  date birth_date  string phone }
  APPOINTMENTS { int id PK  int patient_id FK  int doctor_id FK  datetime appointment_time  string status }
```

## Talablar bo'yicha tekshiruv ro'yxati
| Talab | Qayerda |
|---|---|
| Monolit arxitektura | `monolith/` |
| ≥3 bog'langan jadval | 4 ta: departments, doctors, patients, appointments (`models.py`) |
| ≥4 CRUD, qidirish | 4 ta resurs uchun to'liq CRUD + `?q=` qidiruv (`app.py`) |
| Web-interfeys | `monolith/templates/`, `static/style.css` |
| Bulutga deploy | `docs/DEPLOY_BULUT.md` |
| Docker | `monolith/Dockerfile`, `reminder-service/Dockerfile`, `docker-compose.yml` |
| CI/CD (test, build, deploy) | `.github/workflows/ci-cd.yml` |
| Microservices/Serverless | `reminder-service/` (Flask) + `lambda_function.py` |
| REST API aloqasi | `monolith/reminder_client.py` ↔ `reminder-service/app.py` |
| Xavfsizlik (env, validatsiya) | `.env.example`, `X-API-Key`, `parse_form()` |
| Tahlil | `benchmark/benchmark.py` |
