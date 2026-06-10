FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y postgresql-client && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["sh", "-c", "\
  echo '⏳ Waiting for Postgres...' && \
  until pg_isready -h $DB_HOST -U $DB_USER 2>/dev/null; do sleep 2; done && \
  echo '✅ Postgres ready' && \
  python manage.py migrate && \
  python manage.py seed_products || true && \
  python manage.py runserver 0.0.0.0:${SERVICE_PORT:-8010}"]
