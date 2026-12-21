// Sirve dist/ como lo haría el servidor web de producción (archivo → carpeta/index.html → 200.html)
// y reenvía /api y /uploads al backend. Uso: npm run serve:dist  (http://localhost:4173)
import fs from 'node:fs'
import http from 'node:http'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const DIST = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist')
const BACKEND = (process.env.BACKEND_URL || 'http://localhost:8000').replace(/\/+$/, '')
const PUERTO = Number(process.env.PORT || 4173)
const MIME = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.xml': 'application/xml', '.txt': 'text/plain' }

http
  .createServer(async (req, res) => {
    const u = new URL(req.url, 'http://x')
    try {
      if (u.pathname.startsWith('/api/') || u.pathname.startsWith('/uploads/')) {
        const r = await fetch(BACKEND + u.pathname + u.search)
        res.writeHead(r.status, { 'Content-Type': r.headers.get('content-type') || 'application/octet-stream' })
        return res.end(Buffer.from(await r.arrayBuffer()))
      }
      const p = path.join(DIST, path.normalize(decodeURIComponent(u.pathname)))
      let f = path.join(DIST, '200.html')
      if (p.startsWith(DIST) && fs.existsSync(p) && fs.statSync(p).isFile()) f = p
      else if (p.startsWith(DIST) && fs.existsSync(path.join(p, 'index.html'))) f = path.join(p, 'index.html')
      res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' })
      res.end(fs.readFileSync(f))
    } catch {
      res.writeHead(502).end('error')
    }
  })
  .listen(PUERTO, '127.0.0.1', () => console.log(`dist/ en http://localhost:${PUERTO}`))
