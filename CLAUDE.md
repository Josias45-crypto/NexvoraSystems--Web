# CLAUDE.md — Nexvora Systems

## Al iniciar cada sesión
1. Lee `docs/ESTADO.md` (fase actual, qué está hecho, qué sigue).
2. Consulta `docs/ESPEC.md` para la especificación completa (no la repitas en prompts).
3. Trabaja solo en la fase que se pida. Al terminar, actualiza `docs/ESTADO.md`.

## Stack
- Backend: FastAPI + SQLAlchemy 2 + SQLite (`backend/`). Pydantic v2, auth JWT en cookie httpOnly, bcrypt.
- Frontend (fase 2+): React + Vite + Tailwind (`frontend/`).
- IA: OpenRouter. Avisos: Telegram.
- Despliegue: Docker + Cloudflare Tunnel en servidor casero → nexvoraperu.com.

## Estructura
```
backend/
  app/          main.py, config.py, database.py, models.py, schemas.py, auth.py, quote.py
  app/routers/  public.py (health, sitio público, cotización, login), admin.py (CRUD protegido), crud.py (fábrica CRUD)
  seed.py       conocimiento inicial (idempotente; --force sobrescribe)
  tests/        pytest (solo fórmula de cotización)
  data/         SQLite (ignorado en git)
  uploads/      imágenes subidas (ignorado en git)
frontend/       React + Vite + Tailwind (src/pages, src/components, src/lib)
docs/           ESPEC.md, ESTADO.md
legacy/         web estática antigua (no borrar imágenes: se reutilizan)
```

## Reglas
- **Commits sin líneas de atribución**: nada de `Co-Authored-By` ni `Claude-Session`. Mensajes en español, cortos.
- **Claves y secretos solo en `.env`** (nunca en código ni en el repo). Documenta cada variable nueva en `backend/.env.example`.
- **No correr tests e2e salvo que se pida.** Los tests unitarios (pytest) sí.
- Textos visibles al usuario en español peruano.
- Precios en soles, enteros. La fórmula de cotización vive solo en `backend/app/quote.py`.
- El contenido del negocio (servicios, precios, textos, reglas del bot) se edita desde la BD/panel; el seed solo carga los valores iniciales.

## Comandos (desde `backend/`)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # y completar ADMIN_PASSWORD, JWT_SECRET
python seed.py         # idempotente
uvicorn app.main:app --reload --port 8000   # docs en http://localhost:8000/docs
pytest
```

Frontend (desde `frontend/`, con el backend corriendo en :8000):
```bash
npm install
npm run dev     # http://localhost:5173 (proxy de /api y /uploads)
npm run build
```
