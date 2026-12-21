#!/bin/sh
# Arranque del contenedor: migraciones → seed → uvicorn (un solo worker).
# El build del frontend (si no existe) lo lanza el propio backend en segundo plano una vez que la API responde
# (BUILD_ON_START=true), porque el pre-renderizado necesita leer la API.
set -eu
cd /app/backend

echo "[entrypoint] migraciones (Alembic)…"
python -c "from app.database import init_db; init_db()"

echo "[entrypoint] seed (idempotente)…"
python seed.py

echo "[entrypoint] iniciando uvicorn en :8000"
# --no-proxy-headers: la IP real la resuelve app/security.py (TRUST_PROXY_HEADERS) y no uvicorn.
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --no-proxy-headers --no-server-header
