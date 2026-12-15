FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=5000
WORKDIR /app

COPY monolith/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY monolith/ ./
RUN useradd -m appuser && mkdir -p /app/instance && chown -R appuser /app
USER appuser

EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,os;urllib.request.urlopen('http://localhost:'+os.environ.get('PORT','5000')+'/health')"

CMD ["sh", "-c", "gunicorn --preload -w 2 -b 0.0.0.0:${PORT} wsgi:app"]
