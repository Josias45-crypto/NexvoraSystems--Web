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
- En producción (fase 6) lo sirve el propio backend: archivo → `carpeta/index.html` → `200.html` (la SPA vacía para rutas sin
  pre-renderizar: `/admin`, 404, novedades nuevas). Ver "Despliegue con Docker".

### Chat IA (opcional en local)
Define `OPENROUTER_API_KEY` y `OPENROUTER_MODEL` (un modelo con *tool calling*) en `backend/.env`
(o en un `.env` en la raíz del repo). Sin ellas el chat responde "intenta de nuevo o escríbenos por WhatsApp".

Los secretos van solo en `.env` (ignorado por git).

## Despliegue con Docker (servidor casero)

Una sola imagen (`Dockerfile`) con Python, Node y Chromium: el backend FastAPI sirve `/api/*`, `/uploads/*` y el sitio
(`frontend/dist` pre-renderizado, con `200.html` de respaldo). `docker-compose.yml` levanta además Redis:

| Servicio | Puerto | Notas |
|---|---|---|
| `nexvora-web` | `127.0.0.1:8012` → 8000 | un solo worker de uvicorn (un recordatorio diario, rate limit coherente) |
| `nexvora-redis` | ninguno (red interna) | `REDIS_URL=redis://nexvora-redis:6379/0` ya viene fijado en el compose |

Datos persistentes en volúmenes: `nexvora_data` (SQLite + estado del último build), `nexvora_uploads`, `nexvora_redis`.

Al arrancar el contenedor (`docker/entrypoint.sh`): migraciones → `seed.py` (idempotente) → uvicorn. Si no hay build del
sitio, el backend lo genera en segundo plano en cuanto la API responde (1–3 min; mientras tanto `/` devuelve 503 con
"Estamos preparando el sitio" y `/api` ya funciona).

### Primera vez (todo esto se corre **en el servidor**)
```bash
git clone <URL-del-repo> ~/nexvora-systems && cd ~/nexvora-systems
cp backend/.env.example .env && nano .env     # valores reales, ver abajo
docker compose up -d --build
docker compose ps                             # nexvora-web debe quedar "healthy"
curl -s http://127.0.0.1:8012/api/health      # {"status":"ok"}
```
`.env` (en la raíz del repo, **no se commitea**) mínimo:
```
ENV=production
ADMIN_USER=admin
ADMIN_PASSWORD='<hash bcrypt>'     # python3 -c "import bcrypt,getpass;print(bcrypt.hashpw(getpass.getpass().encode(),bcrypt.gensalt()).decode())"
JWT_SECRET=<mínimo 32 caracteres>   # python3 -c "import secrets;print(secrets.token_urlsafe(48))"
CORS_ORIGINS=https://nexvoraperu.com
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=...
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```
Usa comillas simples en valores con `$` (el hash bcrypt) para que Compose no los interprete. `ENV`, `TRUST_PROXY_HEADERS`,
`SCHEDULER_ENABLED`, `REDIS_URL`, `BUILD_ON_START` y `BUILD_BACKEND_URL` ya los fija `docker-compose.yml`. Opcional: `SITE_URL` (por defecto `https://nexvoraperu.com`).

### Actualizar
```bash
cd ~/nexvora-systems && git pull
docker compose up -d --build        # el contenedor nuevo regenera el build del sitio al arrancar
```

### Logs y operación
```bash
docker compose logs -f nexvora-web          # API, seed, build del sitio
docker compose logs --tail=100 nexvora-redis
docker compose restart nexvora-web
docker compose exec nexvora-web pytest -q   # pruebas dentro del contenedor
# copia de seguridad de la BD
docker compose cp nexvora-web:/app/backend/data/nexvora.db ./nexvora-$(date +%F).db
```

### Reconstruir el sitio tras editar contenido
Panel → **Ajustes → Sitio web → Reconstruir sitio**. Corre `npm run build` (Vite + pre-renderizado) en segundo plano
(un solo build a la vez), publica el resultado solo si terminó bien (si falla, sigue el sitio anterior) y muestra
éxito/error y la fecha de la última reconstrucción. Es manual a propósito: las páginas pre-renderizadas son una foto del
contenido al momento del build.

### Seguridad en producción
- **IP real**: con `TRUST_PROXY_HEADERS=true` se usa `CF-Connecting-IP` (o la entrada más a la derecha de `X-Forwarded-For`),
  solo si la conexión directa viene de una red privada. El puerto solo escucha en `127.0.0.1`.
- **CSP como cabecera HTTP** en todas las respuestas: `FRONTEND_CSP` (sitio, `/admin`) y `API_CSP` (`/api`), en
  `backend/app/security.py`; un test comprueba que `FRONTEND_CSP` coincide con la de `frontend/vite.config.js`.
- El build corre con un entorno mínimo (sin `JWT_SECRET`, claves de IA ni Telegram). Chromium usa `--no-sandbox` dentro del
  contenedor (solo abre la propia página local del build).

### Pendiente en Cloudflare (manual, no lo hace el código)
En Zero Trust → Networks → Tunnels → (el túnel que uses) → **Public Hostname**: agregar `nexvoraperu.com` →
Service `HTTP` → `localhost:8012` (igual que nexvora-learning y redchat). `www.nexvoraperu.com` debe redirigir a la raíz
(Redirect Rule en Cloudflare, o un segundo Public Hostname y una regla de redirección 301 a `https://nexvoraperu.com`).
Comprobar que el DNS de `nexvoraperu.com` sea el CNAME del túnel (lo crea Cloudflare al agregar el hostname).
