# Xizmat modellarini taqqoslash (1-topshiriq)

| Mezon | IaaS | PaaS | SaaS |
|---|---|---|---|
| Nima beriladi | Virtual mashina, tarmoq, disk | Ilovani ishga tushirish muhiti | Tayyor dastur |
| Misollar | AWS EC2, Azure VM, DigitalOcean Droplet, Hetzner | Render, Railway, Heroku, Azure App Service, Google App Engine | Gmail, Microsoft 365, Salesforce |
| OS / runtime / patch | Foydalanuvchi | Provayder | Provayder |
| Ilova kodi | Foydalanuvchi | Foydalanuvchi | Provayder |
| Boshqaruv darajasi | Yuqori | O'rta | Past |
| Sozlash murakkabligi | Yuqori | Past | Juda past |
| Narx modeli | Resurs/soat | Reja/instans | Foydalanuvchi/oy |
| Masshtablash | Qo'lda / skript | Avtomatik (reja bo'yicha) | Provayder hal qiladi |

## Shifoxona loyihasi uchun tanlov
- **PaaS (Render/Railway)** — eng tez deploy: GitHub repo ulanadi, Dockerfile avtomatik quriladi.
- **IaaS (VPS + docker compose)** — CI/CD deploy bosqichi (`docker-compose.prod.yml`) aynan shu uchun yozilgan.
- **SaaS** — o'zimiz yaratmaymiz, lekin tayyor SaaS (masalan, SMS/Email xizmati) eslatma yuborishda ishlatilishi mumkin.

*Hisobotga o'z tajribangiz (deploy vaqti, narx, qiyinchiliklar) asosida natijalarni kiriting.*
