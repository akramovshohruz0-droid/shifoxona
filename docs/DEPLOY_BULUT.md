# Bulutga joylashtirish (qadam-baqadam)

## A) PaaS: Render.com (bepul reja mavjud)
1. Loyihani GitHub'ga yuklang (pastdagi «Git» bo'limiga qarang).
2. render.com → New → **PostgreSQL** yarating, `Internal Database URL` ni nusxalang.
3. New → **Web Service** → repo → Root Directory: `reminder-service` → Runtime: Docker. Env: `REMINDER_API_KEY=...`. Yaratilgan URL ni yozib oling.
4. New → **Web Service** → repo → Root Directory: `monolith` → Runtime: Docker. Env o'zgaruvchilar:
   `DATABASE_URL`, `SECRET_KEY`, `REMINDER_SERVICE_URL` (3-qadamdagi URL), `REMINDER_API_KEY`, `SEED_DEMO=true`.
5. Brauzerda monolit URL ni oching, skrinshot oling.

## B) IaaS: VPS (Ubuntu) + Docker
```bash
curl -fsSL https://get.docker.com | sh
mkdir ~/shifoxona && cd ~/shifoxona && cp .env.example .env && nano .env
```
GitHub repo → Settings → Secrets and variables → Actions:
`SERVER_HOST`, `SERVER_USER`, `SERVER_SSH_KEY` (maxfiy SSH kalit). So'ng `main` ga push qilsangiz, CI/CD avtomatik deploy qiladi.

## C) Serverless: AWS Lambda
1. `reminder-service/core.py` va `lambda_function.py` ni zip qiling.
2. Lambda → Python 3.12 → Handler: `lambda_function.handler` → zip yuklang.
3. API Gateway (HTTP API) → `POST /api/reminders/batch` ni Lambda'ga ulang.
4. Monolitda `REMINDER_SERVICE_URL=https://<api-id>.execute-api.<region>.amazonaws.com` qo'ying.
