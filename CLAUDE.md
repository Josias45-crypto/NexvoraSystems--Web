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
  app/          + security.py (rate limit, CSRF, cabeceras), audit.py (auditoría)
  migrations/   Alembic, 0001→0010 (se aplican solo al arrancar; `alembic revision --autogenerate -m "..."`; la siguiente es 0011)
  seed_media/   imágenes WebP del seed (productos, servicios, banner, portadas, problemas, novedades); se siembran una sola vez
  tests/        pytest (fórmula de cotización + seguridad)
  data/         SQLite (ignorado en git)
  uploads/      imágenes subidas (ignorado en git)
Dockerfile, docker-compose.yml, docker/entrypoint.sh   despliegue (fase 6)
imagenes-nuevas/  originales sin procesar (ignorado en git; se procesan a backend/seed_media/)
frontend/       React + Vite + Tailwind (src/pages, src/components, src/lib, src/admin = panel /admin con lazy)
docs/           ESPEC.md, ESTADO.md
legacy/         web estática antigua (no borrar imágenes: se reutilizan)
```

## Reglas
- **Commits sin líneas de atribución**: nada de `Co-Authored-By` ni `Claude-Session`. Mensajes en español, cortos.
- **Claves y secretos solo en `.env`** (nunca en código ni en el repo). Documenta cada variable nueva en `backend/.env.example`.
- **No correr tests e2e salvo que se pida.** Los tests unitarios (pytest) sí.
- Textos visibles al usuario en español peruano.
- Precios en soles, enteros. La fórmula de cotización vive solo en `backend/app/quote.py`.
- El bot lee precios, horario, contacto y textos en vivo de sus tablas (`app/chat.py`); las entradas del panel Bot son solo para lo que no esté en otra tabla.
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

Servidor (desde la raíz del repo; ver README): `git pull && docker compose up -d --build` (el entrypoint corre migraciones + seed) y luego, en el panel → Ajustes → "Sitio web", **reconstruir** para regenerar el pre-renderizado. `ADMIN_PASSWORD` con hash bcrypt entre **comillas simples** en `.env` (lleva `$`).

## Imágenes: ranuras (panel Imágenes, campo "uso")
Gana la más reciente de cada uso. Sembradas una sola vez (marca `seed_media_<uso>`), sin pisar lo del panel.
- Portadas: `portada_inicio|nosotros|contacto|novedades|productos|servicio|articulo` (y cualquier otra `portada_*`), `fondo_cta`. `PageCover` es el único encabezado: azul marino, texto blanco y carrusel con fundido de todas las `portada_*` (`SEGUNDOS_POR_IMAGEN`); sin imágenes queda azul liso. El pre-renderizado usa `reducedMotion` para incluir solo la primera.
- `problema_<slug del título>` (6 tarjetas de "¿Te suena familiar?"), `producto_<slug>`, `servicio_<slug>`, `banner_servicios`, `foto_perfil`.
- Portada de cada novedad: se elige al crear/editar el artículo.
- Procesar imágenes nuevas: WebP (portadas ≤2100 px, resto ≤1600) en `backend/seed_media/` y registrar el uso en `seed.py`.

En producción: `ENV=production`, `ADMIN_PASSWORD` = hash bcrypt, `JWT_SECRET` fuerte (ver `.env.example`).

BD local desactualizada: `cp data/nexvora.db data/nexvora.db.bak-$(date +%F)` y luego `python seed.py` (aplica migraciones pendientes y siembra sin pisar datos).

Frontend (desde `frontend/`, con el backend corriendo en :8000):
```bash
npm install
npm run dev     # http://localhost:5173 (proxy de /api y /uploads)
npm run build   # vite build + pre-renderizado (necesita la API corriendo; ver README)
npm run test:seo  # verifica dist/ (tras el build, con la API corriendo)
```

## Reglas de seguridad (obligatorias en todas las fases)
- **SQL**: solo ORM / consultas parametrizadas de SQLAlchemy. Prohibido armar SQL con strings o f-strings (`text()` incluido).
- **Validación**: todo input entra por esquemas Pydantic `In` (`extra="forbid"`, tipos, longitudes máx., rangos, `EmailStr`, patrones de teléfono/slug). Esquema nuevo = límites explícitos. Los PATCH usan `make_update` (conserva validaciones).
- **Autorización**: todo `/api/admin/*` va bajo `require_admin` (sesión + CSRF en POST/PUT/PATCH/DELETE). Router o ruta admin nueva → ya cubierta por `test_admin_sin_sesion_401`; no sacarla de `routers/admin.py`.
- **CSRF**: double submit (cookie `nexvora_csrf` + cabecera `X-CSRF-Token`, firmado dentro del JWT). El frontend admin usa siempre `src/admin/api.js`; nunca `fetch` directo a `/api/admin`.
- **Auth**: bcrypt; JWT con `JWT_SECRET` ≥ 32 car. (no arranca si es débil), 8 h (máx. 12); cookie httpOnly + SameSite=Strict (+ Secure en producción). Login con mensaje genérico "Usuario o contraseña incorrectos", 5 fallos seguidos por IP o por usuario → bloqueo temporal de 15 min, aviso por Telegram (`app/alertas.py`; nunca con contraseña ni usuario).
- **Rate limit** en todo endpoint público que escriba o cotice (`rate_limit()` en `app/security.py`). Fase 4 (chat) y fase 5 (citas públicas) deben usarlo.
- **XSS**: React escapa por defecto. Markdown solo con `src/components/Markdown.jsx` (react-markdown + rehype-sanitize, sin HTML crudo). Prohibido `dangerouslySetInnerHTML` con datos de usuario/IA. La salida del bot se renderiza como texto o con ese componente.
- **Subidas**: validar tipo por contenido con Pillow (nunca por extensión/Content-Type), nombre uuid, límite de tamaño, sin SVG, resolver ruta y comprobar que está dentro de `UPLOAD_DIR`.
- **Cabeceras**: CSP, X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy (middleware en `security.py`; HSTS si `ENV=production`). CSP del frontend en `frontend/vite.config.js`: replicarla en el servidor web (fase 6).
- **CORS** solo `CORS_ORIGINS` (nunca `*`). **Producción** (`ENV=production`): sin `/docs` ni `/openapi.json`, errores 500 genéricos (traza solo en log), `ADMIN_PASSWORD` debe ser hash bcrypt, cookies Secure.
- **Secretos y logs**: nunca registrar contraseñas, tokens ni claves de API; los errores 422 no devuelven el valor enviado. Claves de terceros (OpenRouter, Telegram) solo en `.env` y solo en el backend.
- **Auditoría**: logins (ok/fallido) y cada cambio del admin se registran con `audit()` (quién, qué, cuándo, IP). Todo CRUD nuevo debe pasar por `crud_router` o llamar a `audit()`.
- **Esquema de BD**: cambios solo con migración Alembic.
- **Dependencias**: correr `pip-audit` y `npm audit` al terminar cada fase y corregir lo crítico.
- `/admin` lleva `noindex` (meta + `X-Robots-Tag` + `robots.txt`) y no va en el sitemap. El sitemap lo genera el pre-renderizado (`frontend/scripts/prerender.mjs`); no hay sitemap estático.
- **Tests de seguridad** (`backend/tests/test_security.py`) deben seguir pasando; ampliarlos al agregar endpoints.
