import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { SITE_URL, normalizarRuta } from '../lib/siteUrl.js'

function setMeta(attr, key, content) {
  let el = document.head.querySelector(`meta[${attr}="${key}"]`)
  if (!el) {
    el = document.createElement('meta')
    el.setAttribute(attr, key)
    document.head.appendChild(el)
  }
  el.setAttribute('content', content)
}

/**
 * Title, description, Open Graph, canonical y datos estructurados (JSON-LD) por página.
 * Las URLs usan SITE_URL (no window.location) para que el pre-renderizado genere las definitivas.
 */
export default function Seo({ title, description, image, type = 'website', marca = 'Nexvora Systems', jsonLd, noindex = false }) {
  const { pathname } = useLocation()
  const ld = jsonLd ? JSON.stringify(jsonLd) : ''
  useEffect(() => {
    const full = title ? `${title} | ${marca}` : marca
    document.title = full
    const url = SITE_URL + (normalizarRuta(pathname) === '/' ? '/' : normalizarRuta(pathname))
    const img = image ? new URL(image, SITE_URL).href : `${SITE_URL}/og-image.png`
    if (description) {
      setMeta('name', 'description', description)
      setMeta('property', 'og:description', description)
      setMeta('name', 'twitter:description', description)
    }
    setMeta('property', 'og:title', full)
    setMeta('property', 'og:type', type)
    setMeta('property', 'og:url', url)
    setMeta('property', 'og:image', img)
    setMeta('name', 'robots', noindex ? 'noindex, follow' : 'index, follow')
    let link = document.head.querySelector('link[rel="canonical"]')
    if (!link) {
      link = document.createElement('link')
      link.rel = 'canonical'
      document.head.appendChild(link)
    }
    link.href = url

    // JSON-LD: un solo bloque por página (se reemplaza al navegar). JSON.stringify no emite HTML ejecutable.
    document.head.querySelectorAll('script[data-seo-jsonld]').forEach((n) => n.remove())
    if (ld) {
      const s = document.createElement('script')
      s.type = 'application/ld+json'
      s.dataset.seoJsonld = ''
      s.textContent = ld.replace(/</g, '\\u003c')
      document.head.appendChild(s)
    }
  }, [title, description, image, type, marca, pathname, ld, noindex])
  return null
}
