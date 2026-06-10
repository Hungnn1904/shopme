FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    pkg-config \
    default-libmysqlclient-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Wait for MySQL to be truly ready before migrating
CMD ["sh", "-c", "\
  echo '⏳ Waiting for MySQL...' && \
  for i in $(seq 1 30); do \
    python -c \"import MySQLdb; MySQLdb.connect(host='$DB_HOST', user='$DB_USER', passwd='$DB_PASS', db='$DB_NAME')\" 2>/dev/null && break; \
    echo \"  retry $i/30...\"; sleep 3; \
  done && \
  echo '✅ MySQL ready' && \
  python manage.py migrate && \
  python manage.py seed_data || true && \
  python manage.py runserver 0.0.0.0:8000"]
