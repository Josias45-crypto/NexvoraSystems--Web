// Pre-renderizado: tras `vite build`, abre cada ruta pública en Chromium headless y guarda el HTML resultante
// (dist/servicios/index.html, dist/servicios/<slug>/index.html, ...). Genera también sitemap.xml.
// Requiere la API accesible (BACKEND_URL, por defecto http://localhost:8000). SKIP_PRERENDER=1 lo omite.
import fs from 'node:fs'
import http from 'node:http'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright'

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DIST = process.env.DIST_DIR ? path.resolve(process.env.DIST_DIR) : path.join(RAIZ, 'dist')
const BACKEND = (process.env.BACKEND_URL || process.env.VITE_BACKEND_URL || 'http://localhost:8000').replace(/\/+$/, '')
const SITE_URL = (process.env.VITE_SITE_URL || 'https://nexvoraperu.com').replace(/\/+$/, '')

if (process.env.SKIP_PRERENDER === '1') {
  console.log('[prerender] omitido (SKIP_PRERENDER=1)')
  process.exit(0)
}
const fallo = (msg) => {
  console.error(`\n[prerender] ERROR: ${msg}\n`)
  process.exit(1)
}

async function api(ruta) {
  const r = await fetch(BACKEND + ruta, { headers: { Accept: 'application/json' } })
  if (!r.ok) throw new Error(`${ruta} → HTTP ${r.status}`)
  return r.json()
}

// --- 1) Rutas reales desde la API ---
let site, posts
try {
  await api('/api/health')
  site = await api('/api/public/site')
  posts = []
  for (let pagina = 1, paginas = 1; pagina <= paginas; pagina++) {
    const d = await api(`/api/public/posts?page=${pagina}&size=50`)
    paginas = d.pages
    posts.push(...d.items)
  }
} catch (e) {
  fallo(`no se pudo leer la API en ${BACKEND} (${e.message}). Levanta el backend (o define BACKEND_URL) antes de "npm run build".`)
}
const servicios = (site.servicios || []).filter((s) => s.slug !== 'boticasalud') // boticasalud se muestra como producto
const rutas = [
  { ruta: '/' },
  { ruta: '/servicios' },
  ...servicios.map((s) => ({ ruta: `/servicios/${s.slug}` })),
  { ruta: '/productos' },
  { ruta: '/productos/boticasalud' },
  { ruta: '/nosotros' },
  { ruta: '/novedades' },
  ...posts.map((p) => ({ ruta: `/novedades/${p.slug}`, lastmod: p.fecha })),
  { ruta: '/contacto' },
]

// --- 2) Servidor local: estáticos de dist + proxy de /api y /uploads al backend ---
const shell = path.join(DIST, '200.html')
fs.copyFileSync(path.join(DIST, 'index.html'), shell) // el HTML "vacío" de la SPA queda como respaldo (rutas nuevas, /admin, 404)
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.woff2': 'font/woff2', '.woff': 'font/woff', '.txt': 'text/plain', '.json': 'application/json', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' }
const servidor = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x')
  try {
    if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/uploads/')) {
      const r = await fetch(BACKEND + url.pathname + url.search, { method: req.method, headers: { Accept: req.headers.accept || '*/*' } })
      res.writeHead(r.status, { 'Content-Type': r.headers.get('content-type') || 'application/octet-stream' })
      return res.end(Buffer.from(await r.arrayBuffer()))
    }
    const archivo = path.join(DIST, path.normalize(decodeURIComponent(url.pathname)))
    const esAsset = path.extname(archivo) && archivo.startsWith(DIST) && fs.existsSync(archivo) && fs.statSync(archivo).isFile()
    const f = esAsset ? archivo : shell
    res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' })
    res.end(fs.readFileSync(f))
  } catch (e) {
    res.writeHead(502).end('proxy error')
  }
})
await new Promise((ok) => servidor.listen(0, '127.0.0.1', ok))
const ORIGEN = `http://127.0.0.1:${servidor.address().port}`

// --- 3) Chromium headless ---
async function lanzar() {
  const propio = process.env.PRERENDER_CHROME ? { executablePath: process.env.PRERENDER_CHROME } : null
  const intentos = [propio, {}, { channel: 'chrome' }].filter(Boolean)
  let ultimo
  for (const o of intentos) {
    try {
      // En Docker (PRERENDER_NO_SANDBOX=1) Chromium no puede usar su sandbox ni /dev/shm de 64 MB; solo abre nuestra propia página local.
      const args = process.env.PRERENDER_NO_SANDBOX === '1' ? ['--no-sandbox', '--disable-dev-shm-usage'] : []
      return await chromium.launch({ headless: true, args, ...o })
    } catch (e) {
      ultimo = e
    }
  }
  fallo(`no se pudo abrir Chromium (${String(ultimo?.message).split('\n')[0]}). Corre "npx playwright install chromium" o define PRERENDER_CHROME=/ruta/a/chrome.`)
}
const navegador = await lanzar()
const escapaJson = (o) => JSON.stringify(o).replace(/</g, '\\u003c').replace(/>/g, '\\u003e').replace(/&/g, '\\u0026').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029')

const generadas = []
try {
  // reducedMotion: el HTML estático sale solo con la primera imagen de cada portada (sin carrusel a medias).
  const ctx = await navegador.newContext({ viewport: { width: 1280, height: 900 }, locale: 'es-PE', timezoneId: 'America/Lima', reducedMotion: 'reduce' })
  for (const { ruta, lastmod } of rutas) {
    const page = await ctx.newPage()
    const datos = {}
    const errores = []
    page.on('pageerror', (e) => errores.push(e.message))
    page.on('response', async (r) => {
      const u = new URL(r.url())
      if (u.origin === ORIGEN && u.pathname.startsWith('/api/public/') && r.request().method() === 'GET' && r.ok()) {
        try {
          datos[u.pathname + u.search] = await r.json()
        } catch { /* no es JSON */ }
      }
    })
    await page.goto(ORIGEN + ruta, { waitUntil: 'networkidle' })
    const esperado = SITE_URL + (ruta === '/' ? '/' : ruta)
    try {
      await page.waitForFunction((c) => document.querySelector('link[rel="canonical"]')?.href === c && document.querySelector('main h1'), esperado, { timeout: 15000 })
    } catch {
      const final = new URL(page.url()).pathname
      await page.close()
      if (final !== ruta) {
        console.warn(`[prerender] ${ruta} redirige a ${final}: se omite`)
        continue
      }
      fallo(`la ruta ${ruta} no terminó de renderizar (¿404 o error de la API?)`)
    }
    if (errores.length) fallo(`error de JavaScript en ${ruta}: ${errores[0]}`)
    await page.waitForTimeout(250)
    // React crea nodos de texto contiguos por separado ("© ", "2026", " Nexvora"); al serializar el DOM se funden en uno
    // y la hidratación fallaría. Se ponen los mismos separadores <!-- --> que emite el render de servidor de React.
    await page.evaluate(() => {
      const w = document.createTreeWalker(document.querySelector('#root'), NodeFilter.SHOW_TEXT)
      const nodos = []
      while (w.nextNode()) nodos.push(w.currentNode)
      for (const t of nodos) if (t.nextSibling?.nodeType === 3) t.parentNode.insertBefore(document.createComment(' '), t.nextSibling)
    })
    let html = await page.content()
    const nTexto = (await page.evaluate(() => document.querySelector('#root')?.innerText.length)) || 0
    if (nTexto < 200) fallo(`el HTML de ${ruta} casi no tiene texto (${nTexto} caracteres)`)
    html = html
      .replace('<div id="root">', `<div id="root" data-prerender="${ruta}">`)
      .replace('</body>', `<script type="application/json" id="nx-preload">${escapaJson(datos)}</script></body>`)
    const destino = ruta === '/' ? path.join(DIST, 'index.html') : path.join(DIST, ruta, 'index.html')
    fs.mkdirSync(path.dirname(destino), { recursive: true })
    fs.writeFileSync(destino, html)
    generadas.push({ ruta, lastmod })
    console.log(`[prerender] ${ruta}  (${Math.round(html.length / 1024)} KB)`)
    await page.close()
  }
} finally {
  await navegador.close()
  servidor.close()
}

// --- 4) sitemap.xml con las rutas realmente generadas ---
const xml = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;')
const fechaIso = (d) => (d ? new Date(d).toISOString().slice(0, 10) : null)
const urls = generadas
  .map(({ ruta, lastmod }) => {
    const lm = fechaIso(lastmod)
    return `  <url>\n    <loc>${xml(SITE_URL + (ruta === '/' ? '/' : ruta))}</loc>${lm ? `\n    <lastmod>${lm}</lastmod>` : ''}\n  </url>`
  })
  .join('\n')
fs.writeFileSync(path.join(DIST, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`)
console.log(`[prerender] listo: ${generadas.length} páginas + sitemap.xml (${SITE_URL})`)
