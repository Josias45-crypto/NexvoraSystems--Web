# Especificación — Sistema Nexvora Systems

Fuente única de la especificación. Los prompts futuros deben referenciar este archivo en vez de repetirlo.

## 1. Contexto
Convertir la web estática antigua de Nexvora Systems (GitHub Pages, ahora en `legacy/`) en un sistema completo que corre en un servidor casero con Docker + Cloudflare Tunnel en **nexvoraperu.com**.

**Stack:** backend FastAPI + SQLite (SQLAlchemy) · frontend React + Vite + Tailwind · IA vía OpenRouter · avisos por Telegram.

## 2. Fases
1. **Base backend + docs + conocimiento** — modelos, auth admin, endpoints públicos y CRUD, seed, tests de la fórmula.
2. **Web pública rediseñada** — React + Vite + Tailwind; consume la API; reutiliza imágenes de `legacy/`.
3. **Panel admin** — login; edición de settings, servicios, extras, complejidad, conocimiento, disponibilidad, citas y media (subida de imágenes, p. ej. foto de perfil).
4. **Chat IA flotante** — widget en la web pública; modelo vía OpenRouter (`OPENROUTER_MODEL` / setting `openrouter_model`); usa KnowledgeEntry (incl. `reglas_bot`), servicios, extras y la fórmula de cotización; memoria solo durante la sesión del navegador. **Implementado (fase 4):** `POST /api/chat/message`, `GET /api/chat/welcome`, tool calling (`calcular_cotizacion`, `guardar_lead`); con la agenda (fase 5) añade `consultar_horarios` y `confirmar_cita`; si no hay horarios, el lead queda `pendiente_agendar` y el equipo contacta al cliente.
5.5. **SEO y pre-renderizado** — **Implementado (fase 5.5).** `npm run build` = `vite build` + `scripts/prerender.mjs` (Playwright/Chromium headless): HTML estático real de `/`, `/servicios`, `/servicios/:slug` (activos, sin `vendemas` que redirige), `/productos` · `/productos/boticasalud`, `/nosotros`, `/novedades`, `/novedades/:slug` (publicados) y `/contacto`; los datos salen de la API (debe estar accesible en el build). Los datos de la API se incrustan en `<script type="application/json" id="nx-preload">` y la SPA hidrata (`hydrateRoot`) si `#root[data-prerender]` coincide con la ruta; si no, monta normal; tras hidratar revalida la API una vez. `dist/200.html` = SPA vacía para el respaldo del servidor. `sitemap.xml` generado con las rutas reales (+ `lastmod` de novedades); `robots.txt`: permite todo salvo `/admin` y `/api`, y apunta al sitemap. Canonical/OG con `VITE_SITE_URL` (nunca `window.location`). JSON-LD por página (`src/lib/jsonld.js`): `LocalBusiness` en inicio (zonas Huánuco, Tocache, Perú), `Service` con precio "desde" en cada servicio, `BlogPosting` en cada novedad. Textos de inicio/SEO mencionan presencial en Huánuco y Tocache y online en todo el Perú.
5. **Agenda + Telegram** — **Implementado (fase 5).** `app/agenda.py`: horarios libres = Availability (día, inicio/fin, minutos por cita) menos citas `confirmada` (se pisan por solapamiento), hora de Perú, sin ofrecer lo que empieza en menos de 1 h, hasta 30 días. Tools del chat: `consultar_horarios(dias=5)` (máx. 8 opciones, hasta 3 por día, agrupadas por día) y `confirmar_cita(fecha_hora)` (toma el lead de la sesión, estado `confirmada`; índice único parcial en BD → sin doble reserva). Telegram (`app/telegram.py`, httpx, solo salientes, fallos solo al log): aviso de lead nuevo, de cita confirmada y de reprogramación desde el panel. Recordatorio diario 7:00 Perú (APScheduler en el backend): "Hoy tienes N citas", nada si no hay. Panel: en el detalle de la cita se cambia fecha/hora (409 si el horario está ocupado).
6. **Docker + despliegue** — contenedores, volúmenes para SQLite y uploads, Cloudflare Tunnel en nexvoraperu.com.

## 2b. Fase 7 — Catálogo y textos de venta
- **Product** (`products`): nombre, slug, problema (1 frase), beneficios (3 líneas), incluye, no_incluye, nota, precio_desde, mantenimiento_mensual (opcional), activo, orden. Admin `/api/admin/products`; público en `/api/public/site` → `productos`. Web: `/productos` (menú "Productos"); detalle de BoticaSalud en `/productos/boticasalud`. Rutas viejas de VendeMás → 301.
- Escalera de precios: entrada S/500, S/700, S/1,000 (pago único) primero; luego BoticaSalud/AuraModa (S/1,200), agenda, bots, inventario, restaurantes y tienda con pagos. Todos disponibles; precio "desde", final en el diagnóstico gratuito.
- Complementos opcionales y aparte: mantenimiento mensual (precio por producto) y asesoría (`empresa_asesoria_precio`, por sesión de 1 h).
- BoticaSalud (antes VendeMás): sistema de ventas con dos versiones, BoticaSalud (boticas) y AuraModa (ropa y accesorios). Precios: S/1,200 único o S/99/mes.
- Reglas de contenido: sin cifras/testimonios inventados; "negocios y empresas"; "desde Huánuco llegamos a todo el Perú" (sin "presencial/online"); horario lunes a sábado 8:00–19:00 (hora de Perú). El bot nunca promete fechas ni plazos.

## 3. Backend (fase 1)
### Modelos
- **Setting**: clave, valor.
- **Service**: nombre, slug, descripción, incluye_basico, precio_unico, precio_mensual, nota_precio, activo, orden.
- **Extra**: nombre, precio, servicios a los que aplica (M:N; vacío = todos).
- **ComplexityLevel**: nombre, multiplicador, descripción (para el bot).
- **KnowledgeEntry**: categoría, título, contenido, activo, orden.
- **Availability**: día de semana (0=lunes…6=domingo), hora inicio, hora fin, minutos por cita.
- **Appointment**: session_id (chat), nombre, celular, correo, negocio, necesidad, servicio, rango_estimado, fecha_hora, estado (pendiente_agendar/pendiente/confirmada/cancelada/completada; `fecha_hora` nula en pendiente_agendar), resumen_chat, creado.
- **Media**: archivo, tipo, uso (ej. `foto_perfil`).

### Auth
Admin único: usuario y contraseña desde `.env` (bcrypt), JWT en cookie httpOnly.

### Endpoints
- `GET /api/health`
- `GET /api/public/site` — contacto, textos, fundador, servicios activos.
- `POST /api/quote/estimate` — recibe servicio, extras, complejidad → devuelve mínimo/máximo.
- CRUD admin protegido para todos los modelos; subida de imágenes a `backend/uploads`.

### Fase 2 (agregado)
- **Post** (novedades): titulo, slug, resumen, contenido (markdown), imagen_id (Media, opcional), etiqueta, publicado, fecha.
- **Service.plazo**: plazo referencial (texto).
- `GET /api/public/services/{slug}` — servicio activo + extras aplicables + imágenes (Media `uso="servicio_<slug>"`).
- `GET /api/public/posts?page=1&size=9` — solo publicados, orden por fecha desc. → `{items, total, page, size, pages}`.
- `GET /api/public/posts/{slug}` — post publicado con contenido.
- CRUD admin `/api/admin/posts`.

### Fórmula de cotización
`precio = (base_servicio + suma_extras) × multiplicador_complejidad`
`rango = precio ± rango_porcentaje%` (Setting `rango_porcentaje` = 15). Redondear a decenas.

### Variables de entorno (`.env.example`)
ADMIN_USER, ADMIN_PASSWORD, JWT_SECRET, OPENROUTER_API_KEY, OPENROUTER_MODEL, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, DATABASE_URL; Telegram/agenda: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, SCHEDULER_ENABLED, RECORDATORIO_HORA; chat: CHAT_RATE_MAX, CHAT_RATE_VENTANA_MIN, CHAT_MAX_MENSAJES, CHAT_TIMEOUT_SEG. Nunca se versiona un `.env` real.

## 4. Web pública (fase 2)
### Marca
La empresa es **Nexvora Systems**. **BoticaSalud** (antes VendeMás) es solo un producto (sistema de ventas); nunca se usa como nombre de la empresa.

### Rutas
`/` · `/servicios` · `/servicios/:slug` · `/productos` · `/productos/boticasalud` · `/nosotros` · `/novedades` · `/novedades/:slug` · `/contacto` · 404.
- **Inicio:** hero (propuesta de valor), problemas que resolvemos, servicios con "desde S/…", cómo trabajamos (6 pasos), VendeMas destacado, últimas novedades, CTA "Agenda tu diagnóstico gratis".
- **Servicio:** qué incluye el básico, precio desde, extras, plazo referencial, formas de pago, CTA.
- **Nosotros:** foto (Media `foto_perfil`, placeholder si falta) e historia del fundador.
- **Contacto:** formulario (nombre, celular, negocio, mensaje) que abre WhatsApp con el mensaje prellenado; datos y horario.
- Layout: header, footer, botón flotante de WhatsApp y `<ChatWidget/>` (fase 4) fuera de las rutas.

### Contenido
Todo el contenido de negocio viene de la API (`/api/public/site`, servicios, posts). Los textos de cada sección son settings `texto_*`; las listas usan una línea por elemento y ` | ` entre campos.

### Diseño
Claro y profesional (ref. Stripe/Linear): blanco y gris muy claro, azul marino `#0B1B3F`, acento `#2563EB` y cian `#06B6D4`; Plus Jakarta Sans; iconos lucide-react; animaciones discretas al hacer scroll (respetan `prefers-reduced-motion`). Mobile first y accesible (foco visible, alt, contraste, skip link). SEO por página, Open Graph, `lang="es-PE"`.

### Reglas de copy
Persuasivo y honesto: problema → solución → beneficio (tiempo, ventas, orden). Prohibido inventar años de experiencia, clientes, cifras o testimonios. Español peruano, tuteo, CTAs hacia el diagnóstico gratis.

## 5. Panel admin y seguridad (fase 3)
### Panel (`/admin`, lazy, noindex)
Login → Inicio · Citas · Textos de la web · Servicios · Extras y complejidad · Bot (conocimiento + simulador) · Novedades · Imágenes · Ajustes (contacto, horario, cotización, disponibilidad). Estilo de la web pública; sidebar en escritorio y menú en móvil; confirmación antes de borrar; avisos de éxito/error. Las listas de textos se editan como filas (el formato `|` es interno).

### Endpoints agregados
- `PUT /api/admin/settings` — guardado masivo `{valores: {clave: valor}}` con validación por clave (booleanos, % con rango, correo, WhatsApp).
- `GET /api/admin/audit?limit=` — registro de auditoría.
- `POST /api/auth/login` devuelve cookies `nexvora_admin` (httpOnly) y `nexvora_csrf` (legible); `POST /api/auth/logout` las borra.

### Seguridad
Ver "Reglas de seguridad" en `CLAUDE.md`. Resumen: ORM parametrizado; Pydantic estricto (`extra="forbid"`); CSRF double submit en escrituras admin; bcrypt + JWT 8 h + cookie httpOnly/SameSite=Strict/Secure (prod); rate limit de login (5/15 min/IP + bloqueo) y de cotización; subidas validadas por contenido (Pillow), uuid, tamaño y ruta; markdown sanitizado; CSP y demás cabeceras; CORS estricto; `ENV=production` sin docs ni trazas; auditoría; Alembic.

### Variables de entorno nuevas
`ENV`, `JWT_EXPIRE_HOURS` (8), `TRUST_PROXY_HEADERS`, `LOGIN_MAX_INTENTOS`, `LOGIN_VENTANA_MIN`, `LOGIN_BLOQUEO_MIN`, `QUOTE_RATE_POR_MIN`, `MAX_UPLOAD_MB` (documentadas en `.env.example`).

## 6. Conocimiento del negocio (seed)
### Empresa
Nexvora Systems, empresa de software en Huánuco, Perú. Atiende pequeños y medianos negocios en Huánuco/Tocache (presencial) y todo el Perú (online). Enfoque: asistentes de IA que atienden, venden y agendan 24/7, automatizaciones y software a medida. Diferencial: soluciones a medida, sin plantillas, con IA integrada y soporte continuo.

### Fundador
Josias, fundador y CEO. Estudia Ingeniería de Software con Inteligencia Artificial. Ha construido software para empresas mineras y asistentes de IA para pequeños negocios. Stack: Python, FastAPI, React, Node.js, integración de IA.

### Contacto y horario
- Celular/WhatsApp 929 201 444 · correo nexvorassystems@gmail.com · Huánuco, Perú.
- Horario: lunes a sábado 8:00–19:00. Respuesta el mismo día hábil.
- Availability inicial: lunes a sábado 8:00–19:00, citas de 30 min.

### Servicios (precio = versión básica; extras aparte)
| Servicio | Precio | Básico incluye |
|---|---|---|
| Bot / Asistente de IA (WhatsApp, Telegram o web) | S/1,800 único + S/450/mes | Responde preguntas frecuentes, toma datos de clientes, 1 canal |
| Automatización | S/2,000 único + S/150/mes mantenimiento | 1 flujo (recordatorios, reportes o registro de ventas en Excel/Sheets) |
| Landing page | S/950 | 1 página, diseño a medida, botón de WhatsApp, responsive |
| Web corporativa | S/1,800 + S/250/año hosting y dominio | Hasta 5 secciones |
| Sistema a medida | desde S/5,000 + S/200/mes soporte | Inventario, personal, citas, ventas, según requerimiento |
| BoticaSalud (sistema de ventas; versión AuraModa) | S/1,200 único **o** S/99/mes | 4 métodos de pago, inventario con alertas de vencimiento, cuadre de caja, reporte nocturno por WhatsApp, panel de administración |

### Extras
Integración API oficial WhatsApp S/400 · Pasarela de pagos (Yape/Izipay/Mercado Pago) S/500 · Panel de administración S/800 · Agenda/citas S/300 · Reportes automáticos S/250 · Capacitación S/150.
Los mensajes de la API de WhatsApp (cobro de Meta) se facturan aparte.

### Complejidad
- Simple ×1 — pocas funciones, sin integraciones.
- Media ×1.35 — varias funciones o 1 integración.
- Compleja ×1.7 — varias integraciones, muchos usuarios o lógica especial.

### Settings
`rango_porcentaje=15` · `mostrar_igv=false` · `precio_lanzamiento_activo=false` · `precio_lanzamiento_descuento=20` (3 primeros clientes a cambio de testimonio) · `openrouter_model` vacío (se define luego).

### Proceso de trabajo
1. Reunión de diagnóstico gratis por Google Meet, Zoom o videollamada de WhatsApp (20–30 min).
2. Propuesta con precio final y plazo.
3. Adelanto del 50% para iniciar.
4. Desarrollo con avances.
5. Entrega + capacitación.
6. Soporte y mejoras.

### Plazos referenciales (editables)
Landing 1–2 semanas · web corporativa 2–3 · bot 2–3 · automatización 1–3 · sistema a medida 4–8+.

### Formas de pago (editables)
Yape, Plin, transferencia bancaria.

### Comprobante
El precio final y el comprobante se confirman en la reunión.

### Reglas del bot (KnowledgeEntry categoría `reglas_bot`)
- Español peruano, tuteo, cálido y profesional, mensajes cortos.
- Persuasivo pero honesto: nunca inventar funciones, plazos, clientes ni precios fuera de la fórmula.
- Flujo: saludar → entender el negocio y el problema → explicar cómo Nexvora lo resuelve y el beneficio (tiempo, ventas, orden) → dar rango aproximado con la fórmula → aclarar que el precio final se define en la reunión → proponer reunión gratis → pedir nombre, celular, negocio y necesidad (correo opcional) → llamar a guardar_lead → `consultar_horarios` y ofrecer los horarios libres → cuando el cliente elija, `confirmar_cita` y repetir día y hora. Nunca inventa horarios ni dice "confirmada" sin que la herramienta responda ok.
- Nunca dar precio cerrado. Si preguntan algo fuera de tema, responder breve y volver al objetivo.
- Memoria solo durante la sesión del navegador.

## Antiabuso del chat (fase 4.5)
- Mensaje máx. 400 caracteres (esquema y `maxLength` del input). Por sesión: 20 mensajes/10 min y 40 por conversación; por IP: 3 conversaciones nuevas (`/api/chat/welcome`) cada 10 min.
- `app/chat_filter.py` rechaza antes de OpenRouter: manipulación del bot, código/marcado/SQL e inputs repetitivos o sin sentido. Respuesta fija "Cuéntame en pocas palabras qué necesitas para tu negocio 🙂"; el intento se registra en el log (solo los primeros 80 caracteres).
- Redis opcional (`REDIS_URL`): rate limit público compartido (el prompt del bot no se cachea). Sin `REDIS_URL` todo es en memoria.

## Docker y despliegue (fase 6)
- **Una imagen** (`Dockerfile`): API FastAPI + sitio (Vite + pre-renderizado) + Node y Chromium en runtime para reconstruir. El backend sirve `/api/*`, `/uploads/*` y el sitio desde `frontend/dist` (`archivo → carpeta/index.html → 200.html`).
- **Compose**: `nexvora-web` en `127.0.0.1:8012→8000` (como nexvora-learning y redchat-web) y `nexvora-redis` (`redis:alpine`, sin puerto publicado). Volúmenes: datos (SQLite), uploads, redis. `.env` real en la raíz del repo del servidor (no se commitea).
- **Arranque**: migraciones → seed idempotente → uvicorn con 1 worker; si falta el build, se genera en segundo plano con la API ya arriba.
- **Reconstrucción manual** (opción B): `POST /api/admin/site/build` (202/409) y `GET /api/admin/site/build` (estado, última vez, mensaje de error). Panel: Ajustes → Sitio web → "Reconstruir sitio". Un build a la vez; solo se publica si termina bien.
- **Seguridad**: IP real tras el túnel (`TRUST_PROXY_HEADERS`: `CF-Connecting-IP` / `X-Forwarded-For` más a la derecha, solo desde red privada); CSP como cabecera HTTP en todas las respuestas (sitio, API, uploads); `/admin` con `X-Robots-Tag: noindex`.
- **Cloudflare (manual)**: Public Hostname `nexvoraperu.com` → `http://localhost:8012`; `www` redirige a la raíz.
- Variables nuevas: `SITE_URL`, `BUILD_ON_START`, `BUILD_BACKEND_URL`, `FRONTEND_DIR`, `BUILD_STATE_FILE`.
