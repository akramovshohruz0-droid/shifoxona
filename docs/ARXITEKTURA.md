# Arxitektura: oldin va keyin

## 1. Dastlabki (monolit)
```mermaid
flowchart LR
  U[Brauzer] --> M
  subgraph M[Monolit Flask ilova]
    B[Bemorlar] --- D[Shifokorlar] --- Q[Qabullar] --- R[Qabul eslatmalari moduli]
  end
  M --> DB[(PostgreSQL / SQLite)]
```

## 2. Modernizatsiyadan keyin (Microservices)
```mermaid
flowchart LR
  U[Brauzer] --> M[Monolit Flask ilova]
  M --> DB[(PostgreSQL)]
  M -- "HTTP REST: POST /api/reminders/batch (X-API-Key)" --> R[Reminder Service]
  R -. "Serverless variant" .-> L[Lambda / Cloud Function]
```

## 3. CI/CD jarayoni
```mermaid
flowchart LR
  P[git push main] --> T[Test: pytest] --> B[Docker build] --> G[GHCR image] --> S[Server: docker compose pull/up]
```

## Ajratilgan modul: «Qabul eslatmalari»
| Xususiyat | Qiymat |
|---|---|
| Kirish | `appointments[]`: id, patient_name, doctor_name, specialty, appointment_time (ISO) |
| Chiqish | `reminders[]`: appointment_id, remind_at (qabuldan 24 soat oldin), hours_left, urgency (oddiy/yaqin/shoshilinch/o'tgan), message |
| Endpointlar | `GET /health`, `POST /api/reminders`, `POST /api/reminders/batch` |
| Xavfsizlik | `X-API-Key` sarlavhasi (`REMINDER_API_KEY` env orqali) |
| Chidamlilik | Xizmat ishlamasa monolit `legacy_reminders.py` ga qaytadi (fallback) |
| Serverless | `reminder-service/lambda_function.py` (AWS Lambda / API Gateway) |

## Monolit ↔ servis sozlamasi
`REMINDER_SERVICE_URL` bo'sh bo'lsa — eski ichki modul; to'ldirilgan bo'lsa — mikroservis.
