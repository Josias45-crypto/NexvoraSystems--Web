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

### Build de producción con pre-renderizado (SEO)
`npm run build` hace `vite build` y después `scripts/prerender.mjs`: abre cada ruta pública en Chromium headless y guarda
el HTML ya renderizado (`dist/servicios/<slug>/index.html`, `dist/novedades/<slug>/index.html`, …) más `dist/sitemap.xml`.
La app sigue siendo una SPA: al cargar, React hidrata ese HTML.

- **La API debe estar corriendo durante el build** (`BACKEND_URL`, por defecto `http://localhost:8000`): de ella salen
  los servicios activos y las novedades publicadas. Sin API el build falla con un mensaje claro.
- Primera vez: `npx playwright install chromium` (o `PRERENDER_CHROME=/ruta/a/chrome`).
- `VITE_SITE_URL` (por defecto `https://nexvoraperu.com`) fija canonical, Open Graph, JSON-LD y sitemap.
- **Cuándo correrlo:** en cada despliegue y cada vez que cambien servicios, textos o novedades desde el panel
  (las páginas nuevas funcionan igual por la SPA, pero solo salen en el sitemap y con HTML propio tras un nuevo build).
- `npm run build:spa` = solo Vite, sin pre-renderizar (o `SKIP_PRERENDER=1 npm run build`).
- `npm run serve:dist` sirve `dist/` como lo haría producción; `npm run test:seo` verifica el resultado (HTML con texto,
  JSON-LD, sitemap, robots, hidratación sin errores, imágenes con alt/lazy).
- En el servidor web (fase 6): `try_files $uri $uri/index.html /200.html;` — `200.html` es la SPA vacía para rutas sin
  pre-renderizar (`/admin`, 404, novedades nuevas).

### Chat IA (opcional en local)
Define `OPENROUTER_API_KEY` y `OPENROUTER_MODEL` (un modelo con *tool calling*) en `backend/.env`
(o en un `.env` en la raíz del repo). Sin ellas el chat responde "intenta de nuevo o escríbenos por WhatsApp".

Los secretos van solo en `.env` (ignorado por git).
