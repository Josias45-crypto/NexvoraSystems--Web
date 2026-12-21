# Nexvora Systems — nexvoraperu.com

Sistema web de Nexvora Systems: web pública, panel admin, chat IA y agenda.

- `backend/` — API FastAPI + SQLite (auth, CRUD, cotización, chat IA).
- `frontend/` — React + Vite + Tailwind (web pública, `/admin` y chat flotante).
- `legacy/` — web estática antigua, conservada como referencia y fuente de imágenes.
- `docs/` — especificación (`ESPEC.md`) y estado del proyecto (`ESTADO.md`).

Reglas y comandos detallados en `CLAUDE.md`.

## Levantar en local

Requisitos: Python 3.11+ y Node 20+.

### Backend (http://localhost:8000, docs en `/docs`)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # completar ADMIN_PASSWORD y JWT_SECRET (≥ 32 caracteres)
python seed.py           # carga el contenido inicial (idempotente)
uvicorn app.main:app --reload --port 8000
pytest                   # pruebas (sin llamar a servicios externos)
```
Las migraciones de la BD (Alembic) se aplican solas al arrancar.

### Frontend (http://localhost:5173; proxy de `/api` y `/uploads` al backend)
```bash
cd frontend
npm install
npm run dev
npm run build            # build de producción en frontend/dist
```
El panel está en http://localhost:5173/admin.

### Chat IA (opcional en local)
Define `OPENROUTER_API_KEY` y `OPENROUTER_MODEL` (un modelo con *tool calling*) en `backend/.env`
(o en un `.env` en la raíz del repo). Sin ellas el chat responde "intenta de nuevo o escríbenos por WhatsApp".

Los secretos van solo en `.env` (ignorado por git).
