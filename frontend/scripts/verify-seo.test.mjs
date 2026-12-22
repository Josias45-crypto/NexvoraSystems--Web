// Verifica el resultado de `npm run build` (dist/ pre-renderizado). Requiere la API en BACKEND_URL (por defecto :8000).
// Uso: npm run build && npm run test:seo
import assert from 'node:assert/strict'
import fs from 'node:fs'
import http from 'node:http'
import path from 'node:path'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright'

const DIST = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist')
const BACKEND = (process.env.BACKEND_URL || 'http://localhost:8000').replace(/\/+$/, '')
const SITE = (process.env.VITE_SITE_URL || 'https://nexvoraperu.com').replace(/\/+$/, '')
const api = async (r) => (await fetch(BACKEND + r)).json()
const leer = (ruta) => fs.readFileSync(path.join(DIST, ruta, 'index.html'), 'utf8')
const textoVisible = (html) => html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ')
const jsonld = (html) => [...html.matchAll(/<script[^>]*application\/ld\+json[^>]*>([\s\S]*?)<\/script>/g)].map((m) => JSON.parse(m[1]))

let site, posts, servicios

before(async () => {
  site = await api('/api/public/site')
  posts = (await api('/api/public/posts?size=50')).items
  servicios = site.servicios.filter((s) => s.slug !== 'boticasalud')
})

describe('HTML pre-renderizado con texto real', () => {
  test('inicio', () => {
    const html = leer('')
    assert.match(html, /<div id="root" data-prerender="\/">/)
    const t = textoVisible(html)
    assert.ok(t.includes(site.textos.hero_titulo), 'falta el título del hero')
    assert.ok(t.includes('Huánuco') && t.includes('Tocache'), 'falta la cobertura local')
    assert.ok(t.includes(servicios[0].nombre))
    assert.match(html, /<title>[^<]*Nexvora/)
    assert.match(html, /<link rel="canonical" href="https:\/\/nexvoraperu\.com\/">/)
    assert.match(html, /<meta name="description" content="[^"]{60,}/)
    const [ld] = jsonld(html)
    assert.equal(ld['@type'], 'LocalBusiness')
    assert.equal(ld.name, site.empresa.nombre)
    assert.equal(ld.telephone, `+${site.contacto.whatsapp}`)
    const zonas = ld.areaServed.map((z) => z.name)
    assert.ok(zonas.includes('Huánuco') && zonas.includes('Tocache'))
  })

  test('un servicio', () => {
    const s = servicios[0]
    const html = leer(`servicios/${s.slug}`)
    const t = textoVisible(html)
    assert.ok(t.includes(s.nombre) && t.includes(s.descripcion.slice(0, 40)))
    const [ld] = jsonld(html)
    assert.equal(ld['@type'], 'Service')
    assert.equal(ld.name, s.nombre)
    assert.equal(ld.offers.price, s.precio_unico ?? s.precio_mensual)
    assert.equal(ld.offers.priceCurrency, 'PEN')
    assert.ok(html.includes(`href="${SITE}/servicios/${s.slug}"`))
  })

  test('una novedad', () => {
    const p = posts[0]
    const html = leer(`novedades/${p.slug}`)
    assert.ok(textoVisible(html).includes(p.titulo))
    const [ld] = jsonld(html)
    assert.equal(ld['@type'], 'BlogPosting')
    assert.equal(ld.headline, p.titulo)
    assert.equal(ld.datePublished, p.fecha)
    assert.ok(ld.author?.name)
  })

  test('todas las rutas tienen contenido, canonical propio y el JSON-LD no rompe el HTML', () => {
    const rutas = ['', 'servicios', ...servicios.map((s) => `servicios/${s.slug}`), 'productos', 'productos/boticasalud', 'nosotros', 'novedades', ...posts.map((p) => `novedades/${p.slug}`), 'contacto']
    for (const r of rutas) {
      const html = leer(r)
      assert.ok(textoVisible(html).length > 800, `${r}: casi sin texto`)
      assert.ok(html.includes(`<link rel="canonical" href="${SITE}${r ? '/' + r : '/'}">`), `${r}: canonical`)
      jsonld(html)
    }
  })

  test('200.html es la SPA vacía de respaldo', () => {
    assert.match(fs.readFileSync(path.join(DIST, '200.html'), 'utf8'), /<div id="root"><\/div>/)
  })
})

describe('sitemap y robots', () => {
  test('sitemap.xml lista las rutas reales', () => {
    const xml = fs.readFileSync(path.join(DIST, 'sitemap.xml'), 'utf8')
    const locs = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1])
    const esperadas = ['/', '/servicios', ...servicios.map((s) => `/servicios/${s.slug}`), '/productos', '/productos/boticasalud', '/nosotros', '/novedades', ...posts.map((p) => `/novedades/${p.slug}`), '/contacto'].map((r) => SITE + r)
    assert.deepEqual([...locs].sort(), [...esperadas].sort())
    assert.ok(!xml.includes('/admin') && !xml.includes('/api') && !xml.includes('/servicios/boticasalud'))
    assert.match(xml, /<lastmod>\d{4}-\d{2}-\d{2}<\/lastmod>/)
  })

  test('robots.txt', () => {
    const r = fs.readFileSync(path.join(DIST, 'robots.txt'), 'utf8')
    assert.match(r, /Disallow: \/admin/)
    assert.match(r, /Disallow: \/api/)
    assert.ok(r.includes(`Sitemap: ${SITE}/sitemap.xml`))
    assert.ok(!/Disallow: \/\s*$/m.test(r))
  })
})

describe('hidratación e imágenes (navegador)', () => {
  let servidor, origen, navegador
  before(async () => {
    servidor = http.createServer(async (req, res) => {
      const u = new URL(req.url, 'http://x')
      if (u.pathname.startsWith('/api/') || u.pathname.startsWith('/uploads/')) {
        const r = await fetch(BACKEND + u.pathname + u.search)
        res.writeHead(r.status, { 'Content-Type': r.headers.get('content-type') })
        return res.end(Buffer.from(await r.arrayBuffer()))
      }
      // como en producción: archivo, carpeta/index.html o 200.html
      const p = path.join(DIST, path.normalize(decodeURIComponent(u.pathname)))
      let f = path.join(DIST, '200.html')
      if (fs.existsSync(p) && fs.statSync(p).isFile()) f = p
      else if (fs.existsSync(path.join(p, 'index.html'))) f = path.join(p, 'index.html')
      const tipo = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.png': 'image/png', '.woff2': 'font/woff2' }[path.extname(f)] || 'application/octet-stream'
      res.writeHead(200, { 'Content-Type': tipo })
      res.end(fs.readFileSync(f))
    })
    await new Promise((ok) => servidor.listen(0, '127.0.0.1', ok))
    origen = `http://127.0.0.1:${servidor.address().port}`
    navegador = await chromium.launch({ headless: true }).catch(() => chromium.launch({ headless: true, channel: 'chrome' }))
  })
  after(async () => {
    await navegador?.close()
    servidor?.close()
  })

  test('la app se hidrata sin errores y sigue interactiva', async () => {
    for (const ruta of ['/', '/servicios/bot-ia', `/novedades/${posts[0].slug}`, '/nosotros']) {
      const page = await navegador.newPage()
      const problemas = []
      page.on('pageerror', (e) => problemas.push(e.message))
      page.on('console', (m) => m.type() === 'error' && problemas.push(m.text()))
      await page.goto(origen + ruta, { waitUntil: 'networkidle' })
      await page.waitForTimeout(400)
      const hidratado = await page.evaluate(() => {
        const el = document.querySelector('#root header a, #root a')
        return Object.keys(el || {}).some((k) => k.startsWith('__reactFiber') || k.startsWith('__reactProps'))
      })
      assert.ok(hidratado, `${ruta}: React no se enganchó al HTML`)
      assert.deepEqual(problemas, [], `${ruta}: errores en consola`)
      // interactividad real: el chat se abre al hacer clic
      await page.getByRole('button', { name: /chat|asistente/i }).first().click()
      assert.ok(await page.getByRole('dialog').or(page.locator('[role="log"]')).first().isVisible(), `${ruta}: el chat no abre`)
      await page.close()
    }
  })

  test('navegar dentro de la SPA después de hidratar cambia title y canonical', async () => {
    const page = await navegador.newPage()
    await page.goto(origen + '/', { waitUntil: 'networkidle' })
    await page.locator('header a[href="/servicios"]').first().click()
    await page.waitForFunction(() => document.querySelector('link[rel="canonical"]').href.endsWith('/servicios'))
    assert.match(await page.title(), /Servicios/)
    await page.close()
  })

  test('imágenes: alt descriptivo y loading="lazy" salvo la principal', async () => {
    for (const ruta of ['/', '/nosotros', '/productos', '/productos/boticasalud', '/novedades', `/novedades/${posts[0].slug}`]) {
      const page = await navegador.newPage()
      await page.goto(origen + ruta, { waitUntil: 'networkidle' })
      const imgs = await page.$$eval('#root img', (els) => els.map((i) => ({ src: i.getAttribute('src'), alt: i.getAttribute('alt'), decorativa: i.getAttribute('aria-hidden') === 'true', lazy: i.getAttribute('loading'), y: i.getBoundingClientRect().top + window.scrollY })))
      const contenido = imgs.filter((i) => !i.src.includes('logo.webp') && !i.decorativa) // logo y fondos/portadas decorativas (aria-hidden)
      for (const [n, i] of contenido.entries()) {
        assert.ok(i.alt && i.alt.length > 10, `${ruta}: ${i.src} sin alt descriptivo`)
        const principal = n === 0 && i.y < 900 // la imagen de portada, visible al cargar
        if (!principal) assert.equal(i.lazy, 'lazy', `${ruta}: ${i.src} debería ser lazy`)
      }
      await page.close()
    }
  })
})
