# Estado del proyecto

**Fase actual:** 7 completada + ajustes posteriores (logo, cobertura, portadas e imágenes); migraciones hasta la **0010**. Siguiente: desplegar en el servidor (ver README) y revisar en el panel precios/contenido.
Última actualización: 2026-12-22.

## Cómo levantar
**Local** (BD vieja: primero `cp backend/data/nexvora.db backend/data/nexvora.db.bak-$(date +%F)`):
```bash
cd backend && source .venv/bin/activate && python seed.py   # migraciones 0001→0010 + seed
uvicorn app.main:app --reload --port 8000                    # terminal 1
cd ../frontend && npm run dev                                # terminal 2 → http://localhost:5173 (panel en /admin)
```
**Servidor:** `git pull && docker compose up -d --build`, luego Ajustes → "Sitio web" → reconstruir. `.env` del servidor con `ADMIN_PASSWORD='<hash bcrypt>'` entre comillas simples (ver `backend/.env.example`).

**Catálogo:** 10 productos en la tabla `products` (Página Express S/500 … Tienda con pasarela S/3,500) y 6 servicios; se editan desde el panel. **Ranuras de imagen:** ver CLAUDE.md (portadas, `fondo_cta`, `problema_<slug>`).

## Hecho
### Login del panel reforzado
- 5 fallos seguidos por IP **o** por usuario → 429 durante 15 min (Redis; memoria si no hay). Se cuenta antes de comprobar la clave (ráfagas incluidas).
- Mensaje "Usuario o contraseña incorrectos"; bcrypt siempre contra el hash real (mismo tiempo).
- Sesión máx. 12 h (8 por defecto). La app no arranca con `JWT_SECRET` débil o de ejemplo.
- Telegram (`app/alertas.py`): bloqueo y acceso desde IP nueva (según la auditoría), uno por tipo e IP cada 15 min.
- `no-store` en `/admin` y `/api`. Ya existían: IP real de `CF-Connecting-IP`, cabeceras/HSTS, `/api/admin/*` con sesión y CSRF.
- Sin variables ni migraciones nuevas.
- Límite conocido: fallos repetidos contra el usuario admin desde cualquier IP también te bloquean 15 min. Desbloquear:
  `docker compose exec nexvora-redis sh -c "redis-cli --scan --pattern 'nexvora:login:*' | xargs -r redis-cli del"`

### Bot en vivo y "qué incluye" (migración 0010)
- El prompt se arma en cada mensaje, sin caché (se quitó `PROMPT_CACHE_SEG`): productos, servicios, extras, complejidad, settings, textos de Nosotros/proceso/complementos, disponibilidad semanal y promo.
- Se desactivaron las entradas del bot que duplicaban esos datos (solo si seguían originales).
- "Incluye" y beneficios reescritos; la 0010 solo cambia textos que sigan siendo los del seed.
- Manual: cifras escritas dentro de textos libres (`nota_precio`, nota de productos, "desde S/500" en textos web/SEO, horario en textos de contacto/CTA/SEO).
- Por confirmar: formulario de contacto en webs, Landing S/950 vs Express S/500, capacitación (extra S/150) frente a "Entrega y capacitación" del proceso.

### Portadas azul marino con carrusel
- `PageCover` reemplaza el hero del inicio y las franjas de título (Inicio, Servicios, detalles de servicio/producto/novedad, Productos, Nosotros, Contacto, Novedades) y la franja "Cómo trabajamos" (azul lisa, sin imágenes).
- Carrusel solo CSS + efecto React: 5 s, carga diferida, pausa con pestaña oculta, sin animación con `prefers-reduced-motion`. Empieza: cada página por su ranura; Servicios por `portada_articulo`, BoticaSalud por `portada_contacto`.
- Cabecera casi opaca (`bg-white/95`) también arriba del todo.

### Portadas restantes y ajustes de degradado
- Sembradas `portada-inicio`, `portada-servicio`, `portada-articulo` y `fondo-cta` (WebP ≤2100 px): ya no queda ninguna ranura de portada vacía. Degradado del hero: vertical más opaco en móvil (el texto de la imagen no se cuela) y horizontal en escritorio (izquierda para el texto, escena a la derecha); `PageCover` algo más opaco; fondo del CTA con `bg-navy/88`.
- `.env.example` completo (incl. `UPLOAD_DIR` y variables del build del frontend); `.gitignore` excluye `.env`, bases de datos, copias, `uploads/`, `imagenes-nuevas/` y `dist-build/`.

### Logo, cobertura y portadas (post fase 7)
- Logo nuevo (`imagenes-nuevas/nexvora_icono.webp`, solo raster): `frontend/public/` → `favicon.ico` (16/32/48), `favicon-48x48.png`, `favicon-96x96.png`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` (180, fondo #0B1B3F), `logo.webp` (transparente, 512), `og-image.png` (logo sobre azul marino) y `site.webmanifest`. Etiquetas en `frontend/index.html` (base de todas las páginas, también las pre-renderizadas). Se quitaron `favicon.png`, `logo-96.png`, `logo-512.png`. Logo usado en cabecera/pie (`Logo.jsx`), botón y cabecera del chat, login y barra del panel, JSON-LD (`icon-512.png`).
- Migración **0009** (la 0008 ya existía): barrido de "presencial/online/remoto" → "desde Huánuco llegamos a todo el Perú" en settings, conocimiento del bot, servicios, productos y novedades (conserva el resto del texto aunque se haya editado); pisa `texto_seo_inicio` (149 car.); agrega el enlace (4.ª columna) a `texto_problemas`. Seed y `index.html` alineados.
- Portadas: `PageCover` (imagen suave + degradado; sin imagen se ve como antes) en Nosotros, Contacto, Novedades, Productos, detalle de servicio y de novedad; hero de Inicio y fondo del CTA final. Usos en panel Imágenes (sección "Portadas y fondos"): `portada_inicio|nosotros|contacto|novedades|productos|servicio|articulo`, `fondo_cta`. `/api/public/site` expone `portadas` y `problemas_imagenes`.
- "¿Te suena familiar?": cada tarjeta lleva imagen (uso `problema_<slug del título>`, sin pie) y es un enlace (4.ª columna del texto, editable en Textos; solo rutas internas). `/productos#slug` desplaza suave y resalta la tarjeta.
- Novedades: la imagen de portada (editable al crear/editar) ya salía en lista, detalle y `og:image`.
- Imágenes sembradas desde `backend/seed_media/` (WebP; portadas ≤2100 px, resto ≤1600): `portada-{nosotros,contacto,novedades,productos}.webp` (uso `portada_*`), `problema-<slug>.webp` (6 tarjetas) y `novedad-<slug>.webp` (portada de los 2 artículos). Una sola vez por ranura (marca `seed_media_<uso>`); no pisa lo del panel, ni vuelve si se borra. Las 4 ranuras restantes (`portada_inicio|servicio|articulo`, `fondo_cta`) se sembraron después.
- pytest: 192 OK. `npm run build:spa` OK. `npm audit`: 0.

### Imágenes de servicios y banner (post fase 7)
- `backend/seed_media/`: `banner-servicios.webp` (uso `banner_servicios`, entre el título de `/servicios` y las tarjetas) y `servicio-<slug>.webp` para bot-ia, automatizacion, landing-page, web-corporativa y sistema-a-medida (uso `servicio_<slug>`). Siembra una sola vez por imagen (marca `seed_media_<clave>`); no pisa lo subido desde el panel.
- `site.servicios[].imagen` (portada = primera `servicio_<slug>`, o la del producto homónimo → BoticaSalud) y `site.banner_servicios` (la última subida). `ServiceCard` y `ServiceDetail` la muestran con pie "Ejemplo ilustrativo"; sin imagen no hay hueco. Banner eager, el resto lazy.
- Cambiar desde el panel Imágenes: uso `servicio_<slug>` (borrar la sembrada y subir la nueva; la portada es la primera) o `banner_servicios` (gana la más reciente).
- pytest: 186 OK; `npm run build:spa` OK.

### Imágenes de productos (post fase 7)
- 15 mockups en WebP (≤1600 px, ~100 KB) en `backend/seed_media/producto-<slug>-<n>.webp`. `seed.py` los copia a `uploads/` y crea `Media` con `uso=producto_<slug>` **una sola vez por producto** (marca `seed_media_<slug>` en settings); si el producto ya tiene imágenes del panel o se borraron, no vuelve a sembrarlas.
- `site.productos[].imagenes` (API pública); `ProductCard` muestra portada + hasta 2 más y el pie "Ejemplo ilustrativo". Para cambiarlas: panel Imágenes con uso `producto_<slug>`.
- Sin imagen de hero ni de compartir (no había): siguen `og-image.png` y el hero actual. Originales en `imagenes-nuevas/` (ignorado en git).

### Fase 7 — Catálogo, BoticaSalud y textos de venta
- Tabla `products` (migración 0007): nombre, slug, problema, beneficios (3 líneas), incluye, no_incluye, nota, `precio_desde`, `mantenimiento_mensual`, activo, orden. CRUD admin `/api/admin/products` (crear, editar, ocultar, ordenar) y página "Productos" en el panel. Público: `site.productos` en `/api/public/site`; web `/productos` (entrada ≤ S/1,000 primero) y menú "Productos".
- Catálogo seed (10, todos disponibles): Página Express S/500, Catálogo digital S/700, Bot de preguntas frecuentes S/1,000, BoticaSalud S/1,200, AuraModa S/1,200, Agenda de citas S/1,500, Bot de ventas S/1,800, Control de inventario y caja S/2,000, Pedidos para restaurantes S/2,800, Tienda con pasarela de pagos S/3,500. Complementos opcionales: mantenimiento mensual por producto y asesoría (`empresa_asesoria_precio`, S/80 por sesión de 1 h).
- VendeMás → **BoticaSalud** ("Sistema de ventas"; versiones BoticaSalud y AuraModa): servicio `boticasalud`, ruta `/productos/boticasalud`, claves `texto_boticasalud_*`; `/productos/vendemas` y `/servicios/vendemas` → 301 (servidor) y `Navigate` (SPA).
- Textos reescritos (cercanos, cortos), perfil del fundador exacto, horario lunes a sábado 8:00–19:00 (disponibilidad por defecto 8:00–19:00 solo si la tabla estaba vacía), "desde Huánuco llegamos a todo el Perú", sin "presencial/online/pequeños negocios".
- Migración 0007: solo reemplaza textos que sigan siendo los del seed; siempre pisa `fundador_bio`, `fundador_historia`, `horario_atencion`, y las entradas del bot "Josias, fundador y CEO" y "Horario de atención"; barrido VendeMas→BoticaSalud y "pequeños (y medianos) negocios"→"negocios y empresas" en settings, conocimiento, servicios y novedades; desactiva "Plazos referenciales".
- Bot: prompt con catálogo (incluye/no incluye, mantenimiento), asesoría, vocabulario y regla de no prometer fechas ni plazos (el plazo de los servicios ya no entra al prompt).
- pytest: 181 OK. `npm run build:spa` OK (el build completo con prerender necesita la API; no se corrió).
- Supuestos a revisar en el panel: contenido, precios de mantenimiento y de AuraModa (S/1,200 igual que BoticaSalud) son propuesta.

### Fase 6 — Docker y despliegue
- `Dockerfile` (multi-stage): `node_modules` y venv de Python en stages aparte; imagen final `python:3.12-slim` + Node 22 + Chromium del sistema (`PRERENDER_CHROME`, `PRERENDER_NO_SANDBOX=1`), usuario no root (uid 1000). Node queda en runtime para el botón de reconstruir. `HEALTHCHECK` sobre `GET /api/health`. `.dockerignore` (sin `.env`, `data/`, `uploads/`, `node_modules`, `dist`, `.git`; solo `legacy/img`, que usa el seed).
- `docker/entrypoint.sh`: `init_db()` (Alembic) → `seed.py` → `uvicorn --workers 1 --no-proxy-headers`. Si no hay `frontend/dist/200.html`, el backend (`BUILD_ON_START=true`) lanza el build en segundo plano cuando la API ya responde; mientras tanto `/` da 503 "Estamos preparando el sitio".
- `docker-compose.yml`: `nexvora-web` (`127.0.0.1:8012→8000`, volúmenes `nexvora_data` y `nexvora_uploads`, `env_file: .env`) y `nexvora-redis` (`redis:alpine`, sin puertos, volumen opcional, `REDIS_URL=redis://nexvora-redis:6379/0`). `init: true`, `no-new-privileges`, `mem_limit 1536m`.
- Sitio servido por FastAPI (`app/routers/site.py`, montado al final): archivo → `carpeta/index.html` → `200.html`; rutas con extensión inexistentes → 404; protegido contra salirse de `dist/`; `assets/` con caché inmutable, HTML `no-cache`.
- Reconstrucción (`app/sitebuild.py`): `npm run build` con `DIST_DIR=frontend/dist-build` y entorno mínimo (sin secretos); solo si termina bien reemplaza `dist/` (si falla sigue el sitio anterior). Bloqueo (un build a la vez), timeout 15 min, estado en `data/site_build.json` (sobrevive reinicios). Endpoints `GET/POST /api/admin/site/build` (POST → 202, 409 si ya corre, auditado); en Ajustes, sección "Sitio web" con botón, resultado y fecha de la última reconstrucción.
- `TRUST_PROXY_HEADERS` correcto: `CF-Connecting-IP` → entrada más a la derecha de `X-Forwarded-For` (las de la izquierda las escribe el cliente); valida que sea una IP y solo confía si la conexión directa es de red privada/loopback.
- CSP como cabecera HTTP en todas las respuestas: `FRONTEND_CSP` (sitio, `/admin`, 404) y `API_CSP` (`/api`), `UPLOADS_CSP` (`/uploads`); un test la compara con la de `vite.config.js`. `/admin` lleva `X-Robots-Tag: noindex`.
- Variables nuevas: `SITE_URL`, `BUILD_ON_START`, `BUILD_BACKEND_URL`, `FRONTEND_DIR`, `BUILD_STATE_FILE` (documentadas en `.env.example`).
- Tests: `backend/tests/test_site.py` (IP real, CSP, servidor del sitio, traversal, bloqueo y publicación del build). pytest: 174 OK.

### Fase 5.5 — SEO y pre-renderizado
- `frontend/scripts/prerender.mjs` (corre dentro de `npm run build`): levanta un servidor local con `dist/` + proxy al backend, visita 13 rutas con Playwright (rutas de servicios y novedades leídas de la API), guarda el HTML en `dist/<ruta>/index.html`, copia la SPA vacía a `dist/200.html` y escribe `dist/sitemap.xml`. Falla con mensaje claro si la API no está accesible (`BACKEND_URL`) o si una ruta no renderiza. `SKIP_PRERENDER=1` / `npm run build:spa` lo omiten.
- Hidratación: `main.jsx` usa `hydrateRoot` solo si el HTML es de esa misma ruta; los datos de la API van en `#nx-preload` (JSON, compatible con la CSP) y se revalidan una vez al cargar. El prerender inserta `<!-- -->` entre nodos de texto contiguos (si no, React da error #418).
- SEO: canonical/OG con `SITE_URL`; `<meta robots>` (404 con `noindex`); JSON-LD `LocalBusiness` / `Service` / `BlogPosting` (`src/lib/jsonld.js`); `robots.txt` (permite todo salvo `/admin` y `/api`, + `Sitemap:`).
- Textos: migración 0006 (y seed) con cobertura "presencial en Huánuco y Tocache, online en todo el Perú" en etiqueta del hero, footer y títulos/descripciones SEO; solo reemplaza valores que sigan siendo los originales del seed. "Nosotros" ya lo decía en su introducción.
- Imágenes: `alt` descriptivo y `loading="lazy"` en todas salvo la principal de cada página (portada de BoticaSalud y de la novedad); cubierto por test.
- Correcciones al paso: `assetsInlineLimit: 0` (una fuente base64 incrustada la bloqueaba la CSP `font-src 'self'`); `fecha()` fija UTC→`America/Lima` para que el HTML y el navegador (cualquier zona horaria) muestren la misma fecha.
- Pruebas: `npm run test:seo` (`scripts/verify-seo.test.mjs`, 10 pruebas): HTML de `/`, un servicio y una novedad con texto real y JSON-LD válido, todas las rutas con contenido y canonical, sitemap = rutas reales, robots, hidratación sin errores ni advertencias de consola (también con `TZ=Asia/Tokyo`), chat interactivo tras hidratar, navegación SPA, alt/lazy. pytest: 155 OK.
- Lighthouse (móvil, build servido en local con `npm run serve:dist`): inicio y `/servicios/bot-ia` → Rendimiento 100, SEO 100, Accesibilidad 100, Buenas prácticas 100 (LCP 1.1–1.2 s, CLS 0). Medido sin compresión ni CDN: producción detrás de Cloudflare debería igualar o mejorar.
- Playwright agregado como devDependency (`npx playwright install chromium` la primera vez). `npm audit`: 0.

### Fase 5 — Agenda + Telegram
- `app/agenda.py`: horarios libres (Availability − citas `confirmada`, por solapamiento), agrupados por día; hora de Perú (`America/Lima`); no ofrece lo que empieza en <1 h; reserva hasta 30 días; "N días hábiles" = días con algún horario libre.
- Chat: tools `consultar_horarios(dias=5)` (máx. 8, hasta 3 por día repartidos mañana/tarde) y `confirmar_cita(fecha_hora)`. El lead se liga a la conversación con `appointments.session_id` (migración 0005); `confirmar_cita` solo toca el lead de esa sesión y solo acepta horarios de la lista libre. Prompt y regla `reglas_bot` "Flujo de conversación" actualizados (la migración 0005 reemplaza el texto viejo del seed solo si no fue editado; en BD nuevas ya viene del seed).
- Sin doble reserva: índice único parcial `uq_cita_confirmada_fecha` (fecha_hora donde estado='confirmada'); si dos peticiones chocan, una recibe "se acaba de ocupar, elige otro".
- `app/telegram.py`: `enviar_telegram(texto)` con httpx (texto plano, timeout 6 s). Sin token o con error → solo log (sin URL/token); nunca rompe al cliente. `python -m app.telegram "hola"` para probar. El logger `httpx` se sube a WARNING porque su INFO imprime la URL con el token.
- Avisos: lead nuevo (no en actualizaciones del mismo lead), cita confirmada (con fecha y hora) y "Cita reprogramada" (antes/ahora) desde el panel.
- Recordatorio diario 7:00 Perú con APScheduler (`app/scheduler.py`, arranca en el lifespan): "Hoy tienes N citas: …"; sin citas no manda nada. `SCHEDULER_ENABLED`, `RECORDATORIO_HORA`.
- Panel: detalle de cita con fecha/hora editable (reprogramar) + estado; 409 si choca con otra confirmada; confirmar sin fecha → 422. `crud_router` ganó el hook `on_saved` (se ejecuta tras el commit).
- Tests: 155 (28 nuevos en `tests/test_agenda.py`; Telegram siempre simulado por un fixture autouse que prohíbe la API real). `npm run build` OK, `npm audit` 0, `pip-audit`: solo `setuptools` del venv.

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

### Fase 4 — Chat con IA
- Backend: `app/chat.py` (prompt dinámico desde la BD, cliente OpenRouter con timeout y 1 reintento, herramientas), `routers/chat.py`,
  `app/quote_service.py` (cotización contra la BD extraída de `public.py`; la fórmula sigue solo en `quote.py`).
  - `GET /api/chat/welcome` (bienvenida generada: setting `chat_bienvenida` si existe; si no, se compone con empresa y servicios activos).
  - `POST /api/chat/message` `{session_id, mensaje, historial}` → `{respuesta, lead_guardado, limite}`. Errores del proveedor → 503 con
    mensaje "intenta de nuevo o escríbenos por WhatsApp" (detalle solo en el log, sin la clave).
  - Tool calling: `calcular_cotizacion(servicio_slug, extras[], complejidad)` (solo devuelve mínimo–máximo de `quote.py`; argumentos validados,
    campos extra rechazados) y `guardar_lead(nombre, celular, negocio, necesidad, correo?, servicio_slug?, extras?, complejidad?)` →
    `Appointment` con estado `pendiente_agendar`, `fecha_hora` nula, `resumen_chat` y `rango_estimado` calculado por el servidor. Mismo celular
    pendiente → se actualiza, no se duplica. Audita `lead_chat`.
  - Prompt: reglas fijas + `reglas_bot` + settings en lista blanca (`empresa_/contacto_/horario_/fundador_`, rango y promo) + servicios, extras,
    complejidad y conocimiento activos. Nunca claves, JWT ni datos de citas. Historial del cliente solo `user`/`assistant`.
  - Límites (ver 4.5 para los vigentes): 1000 car./mensaje, 20 mensajes/10 min por IP (429), 40 mensajes por conversación (historial + contador de sesión en el servidor;
    al llegar responde sugiriendo WhatsApp con `limite: true`, sin llamar al modelo).
  - Migración 0004: `appointments.fecha_hora` nullable. `.env` se lee de `backend/.env` y del `.env` de la raíz.
- Frontend: `<ChatWidget/>` (burbuja sobre el botón de WhatsApp, panel, Markdown sanitizado, "escribiendo…", error de red con Reintentar,
  reiniciar, botón WhatsApp siempre visible, `role="log"` + `aria-live`, foco y Escape). Sesión e historial en `sessionStorage`.
  Panel admin: estado `pendiente agendar` en Citas e Inicio.
- Tests: 104 (16 nuevos de chat con OpenRouter simulado: cotización sin números inventados, lead, rate limit, tope de mensajes, fallos del proveedor).
- `pip-audit` y `npm audit`: sin vulnerabilidades. `npm run build` OK.

### Fase 4.5 — Antiabuso, precios y textos
- Chat: mensaje máx. 400 car. (backend + frontend); máx. 3 conversaciones nuevas por IP cada 10 min (`/api/chat/welcome` responde `limite: true` con mensaje de espera y el widget bloquea el input). Se mantienen 20 msgs/10 min y 40 por conversación.
- `app/chat_filter.py`: rechaza sin llamar a OpenRouter manipulación del bot, código/HTML/SQL y repetición/sinsentido; respuesta genérica amable; log con IP y solo 80 caracteres. Regla "Seguridad" nueva en `reglas_bot`.
- Redis **preparado, no activo**: `app/cache.py` + `RedisWindow` en `security.py` (rate limit público) y caché del system prompt 2 min (`PROMPT_CACHE_SEG`). Solo actúa con `REDIS_URL`; sin ella (o sin el paquete, o si Redis cae) usa memoria. El login guard sigue en memoria. **Fase 6: agregar el contenedor de Redis y `REDIS_URL=redis://redis:6379/0` en `.env`.**
- Precios nuevos y textos de servicios/fundador reescritos en `seed.py` (sin SENATI ni "autodidacta"). El seed no sobrescribe datos existentes: en una BD ya sembrada correr `python seed.py --force` (pisa lo editado en el panel) o editar desde el panel. El simulador admin usa la BD, así que toma los precios nuevos tras el seed.
- Tests: 127. `npm run build` OK, `npm audit` 0. `pip-audit`: solo `setuptools` del venv (no es dependencia).

### Fase 3 — Panel admin + seguridad
- Panel en `frontend/src/admin` (ruta `/admin`, cargado con `lazy`, chunk aparte de ~78 KB). Secciones: Inicio, Citas, Textos de la web
  (por sección; listas como filas con agregar/quitar/reordenar, sin mostrar `|`), Servicios (con imágenes), Extras y complejidad,
  Bot (conocimiento por categoría + simulador de cotización), Novedades (editor markdown + vista previa), Imágenes (galería + foto del
  fundador en un clic), Ajustes (contacto, horario, cotización, disponibilidad semanal, actividad reciente).
- Backend: CSRF double submit, rate limit de login (5 fallos / 15 min por IP, bloqueo 15 min) y de `/api/quote/estimate`,
  cabeceras de seguridad, CORS estricto, modo producción, auditoría (`audit_log`, `GET /api/admin/audit`), `PUT /api/admin/settings`
  (guardado masivo con validación por clave), subida validada con Pillow, esquemas Pydantic estrictos (`extra="forbid"`).
- Alembic: migraciones 0001–0003 aplicadas al arrancar; las BD creadas en fases 1–2 se estampan automáticamente. Se eliminó el parche `_add_missing_columns`.
- Tests: 88 (11 de cotización + 77 de seguridad: rutas admin sin sesión → 401, login/bloqueo, CSRF, subida falsa, SQLi/XSS, cabeceras, CORS, auditoría).
- `pip-audit`: sin vulnerabilidades. `npm audit`: 0 vulnerabilidades.

## Decisiones / supuestos de la fase 5.5
- El HTML pre-renderizado es una foto del contenido al momento del build: tras editar servicios/textos/novedades en el panel hay que volver a correr `npm run build` para actualizar HTML y sitemap (fase 6: automatizarlo, p. ej. un job o script de despliegue). Mientras tanto la SPA revalida contra la API al cargar y las novedades nuevas funcionan por el respaldo `200.html`.
- `/novedades?pagina=N` no se pre-renderiza (solo la primera página); `/admin` no se pre-renderiza ni va en el sitemap.
- Las novedades no tienen autor propio: el JSON-LD `BlogPosting` firma la empresa (Organization). No se inventaron dirección exacta, coordenadas ni redes (`sameAs`); el teléfono sale del WhatsApp configurado.
- `legacy/sitemap.xml` es de la web antigua y no se sirve; el nuevo se genera en cada build. Para Search Console: enviar `https://nexvoraperu.com/sitemap.xml`.
- En el servidor web (fase 6) servir con `try_files $uri $uri/index.html /200.html`, replicar la CSP de `vite.config.js` y no cachear `index.html` por mucho tiempo.

## Decisiones / supuestos de la fase 5
- Las fechas de citas son hora local de Perú sin zona (naive); si el cliente de la API manda zona, se convierte a Lima.
- Una cita ocupa un bloque igual a `minutos_por_cita` de ese día; solo las `confirmada` bloquean (pendiente/cancelada/completada no).
- Si el cliente ya tiene cita confirmada en la sesión, el bot no la cambia (que escriba por WhatsApp); el admin reprograma desde el panel.
- El aviso de Telegram es síncrono (máx. 6 s) dentro de la petición; si Telegram está caído el chat responde igual.
- El scheduler corre dentro del proceso: con varios workers de uvicorn habría un recordatorio por worker (poner `SCHEDULER_ENABLED=false` en los demás). Si el servidor está apagado a las 7:00 se manda al encender si pasó menos de 1 h.
- El bot ya no cae a "el equipo te contactará" salvo que no haya horarios libres.

## Decisiones / supuestos de la fase 4
- (Reemplazado en la fase 5) El bot ya ofrece horarios y confirma citas.
- Rate limit y contador de sesión en memoria (como en fase 3). El tope de 40 mensajes cuenta 20 mensajes del cliente por sesión en 24 h.
- El prompt mide ~10 000 caracteres (~3 000 tokens) con el seed; crece con el conocimiento que agregues en el panel.
- Para el modelo, `OPENROUTER_MODEL` (env) tiene prioridad sobre el setting `openrouter_model`. Debe soportar tool calling.
- No hay UI en el panel para `chat_bienvenida` (se puede crear el setting por la API de settings); sin él, la bienvenida se compone sola.
- Las imágenes en las respuestas del bot se ocultan (CSP + CSS); los enlaces se abren en pestaña nueva.

## Decisiones / supuestos de la fase 3
- Rate limit y bloqueo en memoria (un solo proceso/worker; se reinician al reiniciar). Suficiente para el servidor casero; con varios workers habría que moverlo a la BD.
- Detrás de Cloudflare Tunnel poner `TRUST_PROXY_HEADERS=true` (IP real); solo si el backend no es accesible directo desde internet.
- Sesión de 8 h (`JWT_EXPIRE_HOURS`). Al expirar, el panel vuelve al login con aviso.
- Las listas de textos se guardan igual que antes (`a | b` por línea); el panel convierte y reemplaza cualquier `|` escrito por `/`.
- Al subir una foto de perfil se borran las anteriores. SVG no se acepta. Límite 5 MB y 40 MP.
- El simulador usa el endpoint público de cotización (misma fórmula que el bot).
- Imágenes de servicios = Media `uso="servicio_<slug>"`; portada de novedad se elige de la galería.
- CSP del frontend: meta en el build + cabeceras en `vite preview`; en producción hay que enviarla desde el servidor web (fase 6). No hay sitemap nuevo todavía: `/admin` y `/api` están en `robots.txt`.
- La API devuelve 422 con `{detail, errores:[{campo, mensaje}]}` sin eco del valor enviado.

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
- Migraciones con Alembic desde la fase 3 (antes `create_all`).
- Uploads: solo PNG, JPEG, WEBP, GIF (SVG excluido por seguridad), máx. 5 MB.

## Sigue
- Desplegar en el servidor (README → "Despliegue con Docker") y agregar en Cloudflare Zero Trust el Public Hostname `nexvoraperu.com` → `http://localhost:8012` (+ `www` redirigiendo a la raíz).
- Rellenar en el `.env` del servidor: `ADMIN_PASSWORD` (hash), `JWT_SECRET`, `CORS_ORIGINS`, `OPENROUTER_*`, `TELEGRAM_*`.

## Pendientes / ideas
- Si algún día se quieren citas desde formularios públicos (fuera del chat), usar `agenda.slots_libres` con `rate_limit()`.
- Un solo worker de uvicorn: el login guard y el recordatorio diario viven en el proceso. Si algún día hay varios workers, mover el login guard a Redis y dejar `SCHEDULER_ENABLED` solo en uno.
- Build del sitio ~1–3 min y ~500 MB de RAM por Chromium; el contenedor lo regenera al recrearse (el `dist` no está en un volumen a propósito, para que cada despliegue publique el frontend nuevo).
