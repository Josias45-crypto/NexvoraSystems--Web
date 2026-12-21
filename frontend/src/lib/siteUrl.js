/** URL pública del sitio (canonical, Open Graph, JSON-LD, sitemap). Cambiable con VITE_SITE_URL al construir. */
export const SITE_URL = (import.meta.env.VITE_SITE_URL || 'https://nexvoraperu.com').replace(/\/+$/, '')

/** Ruta sin barra final (salvo la raíz), para canonical y comparaciones. */
export const normalizarRuta = (p) => (p.length > 1 ? p.replace(/\/+$/, '') : p) || '/'
