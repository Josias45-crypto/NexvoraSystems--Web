# Estado del proyecto

**Fase actual:** 1 completada → siguiente: **Fase 2 (web pública rediseñada)**.
Última actualización: 2026-12-20.

## Hecho
### Fase 1 — Base backend + docs + conocimiento
- Sitio antiguo movido a `legacy/` (imágenes conservadas en `legacy/img/`).
- `CLAUDE.md`, `docs/ESPEC.md`, `docs/ESTADO.md`.
- Backend FastAPI + SQLite en `backend/`:
  - Modelos: Setting, Service, Extra (M:N con Service), ComplexityLevel, KnowledgeEntry, Availability, Appointment, Media.
  - Auth admin único (usuario/contraseña de `.env`, bcrypt, JWT en cookie httpOnly `nexvora_admin`).
  - Endpoints públicos: `/api/health`, `/api/public/site`, `/api/quote/estimate`, `/api/auth/login|logout|me`.
  - CRUD admin en `/api/admin/{settings,services,extras,complexity-levels,knowledge,availability,appointments,media}` + `POST /api/admin/media/upload`.
  - `seed.py` idempotente con todo el conocimiento inicial.
  - Tests pytest de la fórmula (`tests/test_quote.py`).

## Decisiones / supuestos de la fase 1
- `ADMIN_PASSWORD` acepta hash bcrypt (recomendado) o texto plano (se hashea en memoria al arrancar).
- Variables extra opcionales: `COOKIE_SECURE`, `CORS_ORIGINS`, `JWT_EXPIRE_HOURS`, `MAX_UPLOAD_MB`, `UPLOAD_DIR`.
- Extras: lista de servicios vacía = aplica a todos. Seed: todos los extras aplican a todos los servicios menos VendeMas, que solo admite "Capacitación".
- Web corporativa: `precio_mensual` vacío; los S/300/año van en `nota_precio`. VendeMas: S/1,500 único **o** S/119/mes (alternativos).
- Sistema a medida: base de cotización = S/6,500 ("desde").
- Settings públicos: los que empiezan con `empresa_`, `contacto_`, `horario_`, `fundador_`, `texto_`.
- Si `precio_lanzamiento_activo=true`, `/api/quote/estimate` devuelve además el rango con descuento.
- Foto del fundador: última Media con `uso="foto_perfil"`.
- Sin migraciones (Alembic) todavía: las tablas se crean con `create_all`.
- Uploads: solo PNG, JPEG, WEBP, GIF (SVG excluido por seguridad), máx. 5 MB.

## Sigue
- **Fase 2:** `frontend/` con React + Vite + Tailwind; web pública que consume `/api/public/site` y `/api/quote/estimate`; reutilizar imágenes de `legacy/img/`.
- Fase 3: panel admin. Fase 4: chat IA. Fase 5: agenda + Telegram. Fase 6: Docker + despliegue.

## Pendientes / ideas
- Endpoint público de horarios libres y de creación de cita (fase 5).
- Considerar Alembic antes de producción (fase 6).
