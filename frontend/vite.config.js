import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// En desarrollo, /api y /uploads se envían al backend FastAPI (uvicorn en :8000).
const backend = process.env.VITE_BACKEND_URL || 'http://localhost:8000'
const proxy = {
  '/api': { target: backend, changeOrigin: true },
  '/uploads': { target: backend, changeOrigin: true },
}

// Content-Security-Policy del frontend. En producción la envía el backend (FRONTEND_CSP en backend/app/security.py):
// mantener ambas iguales (lo comprueba backend/tests/test_site.py).
// 'unsafe-inline' en style-src solo por los atributos style de React (animaciones); los scripts NO permiten inline.
const CSP = [
  "default-src 'self'",
  "script-src 'self'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join('; ')

const securityHeaders = {
  'Content-Security-Policy': CSP,
  'X-Frame-Options': 'DENY',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
}

// Solo en build: meta CSP en index.html (en dev, Vite inyecta scripts inline y la rompería).
const cspMeta = {
  name: 'nexvora-csp-meta',
  apply: 'build',
  transformIndexHtml: (html) =>
    html.replace(
      '<meta charset="UTF-8" />',
      `<meta charset="UTF-8" />\n    <meta http-equiv="Content-Security-Policy" content="${CSP.replace('frame-ancestors \'none\'; ', '').replace('; frame-ancestors \'none\'', '')}" />`,
    ),
}

export default defineConfig({
  plugins: [react(), tailwindcss(), cspMeta],
  // Sin fuentes/imágenes en base64 dentro del CSS: la CSP (font-src 'self', img-src 'self' data:) las bloquearía.
  build: { assetsInlineLimit: 0, outDir: process.env.DIST_DIR || 'dist' },
  server: { port: 5173, proxy },
  preview: { proxy, headers: securityHeaders },
})
