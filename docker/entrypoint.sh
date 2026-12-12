#!/bin/sh
# Tunggu pangkalan data, migrasi, masukkan data awal, kemudian jalankan arahan (gunicorn).
set -e

if [ -n "$POSTGRES_DB" ]; then
  echo "[entrypoint] Menunggu PostgreSQL di ${POSTGRES_HOST:-db}..."
  python - <<'PY'
import os, sys, time
import psycopg
dsn = (f"dbname={os.environ['POSTGRES_DB']} user={os.environ.get('POSTGRES_USER','peribahasa')} "
       f"password={os.environ.get('POSTGRES_PASSWORD','')} host={os.environ.get('POSTGRES_HOST','db')} "
       f"port={os.environ.get('POSTGRES_PORT','5432')}")
for i in range(40):
    try:
        psycopg.connect(dsn, connect_timeout=3).close()
        sys.exit(0)
    except Exception as e:
        print(f"  belum sedia ({e.__class__.__name__}), cuba lagi...", flush=True)
        time.sleep(2)
sys.exit("PostgreSQL tidak dapat dihubungi")
PY
fi

echo "[entrypoint] Migrasi pangkalan data"
python manage.py migrate --noinput

echo "[entrypoint] Data awal (hanya jika kosong)"
python manage.py seed_peribahasa --if-empty

if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py createsuperuser --noinput --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" 2>/dev/null \
    && echo "[entrypoint] Akaun admin dicipta" || echo "[entrypoint] Akaun admin sudah wujud"
fi

exec "$@"
