# Estado del proyecto

**Fase actual:** 2 completada → siguiente: **Fase 3 (panel admin)**.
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

### Fase 2 — Web pública + novedades
- Backend:
  - Modelo `Post` (titulo, slug, resumen, contenido markdown, imagen_id → Media, etiqueta, publicado, fecha).
  - `Service.plazo` (plazo referencial). Mini-migración en `init_db` que agrega columnas nuevas a tablas existentes.
  - CRUD admin `/api/admin/posts`. Públicos: `GET /api/public/posts?page=&size=` (solo publicados, paginado),
    `GET /api/public/posts/{slug}`, `GET /api/public/services/{slug}` (con extras aplicables e imágenes).
  - Seed: settings `texto_*` (copy de todas las secciones + SEO), `fundador_historia`, `empresa_formas_pago`,
    plazos por servicio, 2 posts publicados y 2 capturas de VendeMas copiadas de `legacy/img` a `uploads/` (Media `servicio_vendemas`).
- Frontend `frontend/` (React 19 + Vite + Tailwind v4 + React Router 7, lucide-react, react-markdown, Plus Jakarta Sans self-hosted):
  - Rutas: `/`, `/servicios`, `/servicios/:slug`, `/productos/vendemas`, `/nosotros`, `/novedades` (`?pagina=N`),
    `/novedades/:slug`, `/contacto`, 404.
  - Layout con header (menú móvil), footer, botón flotante de WhatsApp y `<ChatWidget/>` vacío fuera de las rutas.
  - Todo el contenido viene de la API; SEO por página (title, description, OG, canonical), `lang="es-PE"`, favicon/og-image desde el logo.
  - Proxy de Vite: `/api` y `/uploads` → `localhost:8000` (configurable con `VITE_BACKEND_URL`).

## Decisiones / supuestos de la fase 2
- Listas editables en settings `texto_*`: un elemento por línea, campos separados por ` | `
  (ej. `texto_problemas`: `título | problema | solución`; `texto_proceso_pasos`: `título | descripción`).
- `texto_hero_chat`: conversación de ejemplo del hero (`cliente | …` / `asistente | …`), marcada como "ejemplo ilustrativo".
- Imágenes de un servicio = Media con `uso="servicio_<slug>"`. Foto del fundador = Media `foto_perfil` (si no hay, placeholder con iniciales).
- `/servicios/vendemas` redirige a `/productos/vendemas`. VendeMas se muestra como producto, no como nombre de la empresa.
- CTAs de diagnóstico abren WhatsApp (`contacto_whatsapp`) con mensaje prellenado; el botón del header lleva a `/contacto`.
- Iconos por slug de servicio y etiquetas de UI ("Qué incluye", "Extras disponibles") están en el frontend (presentación, no negocio).
- SEO en SPA: las meta se actualizan en cliente; `index.html` trae valores por defecto. Considerar prerender/SSR si hace falta (fase 6).
- `fundador_historia` redactada solo con datos de la especificación; editable desde el panel.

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
- **Fase 3:** panel admin (incluir posts, subida de imágenes para posts/servicios y edición de los textos `texto_*`).
- Fase 4: chat IA en `<ChatWidget/>`. Fase 4: chat IA. Fase 5: agenda + Telegram. Fase 6: Docker + despliegue.

## Pendientes / ideas
- Endpoint público de horarios libres y de creación de cita (fase 5).
- Considerar Alembic antes de producción (fase 6).
- Fase 6: servir `frontend/dist` con fallback SPA a `index.html`; sitemap.xml y robots.txt nuevos.
