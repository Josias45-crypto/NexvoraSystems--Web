import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

function setMeta(attr, key, content) {
  let el = document.head.querySelector(`meta[${attr}="${key}"]`)
  if (!el) {
    el = document.createElement('meta')
    el.setAttribute(attr, key)
    document.head.appendChild(el)
  }
  el.setAttribute('content', content)
}

/** Title, description, Open Graph y canonical por página. */
export default function Seo({ title, description, image, type = 'website', marca = 'Nexvora Systems' }) {
  const { pathname } = useLocation()
  useEffect(() => {
    const full = title ? `${title} | ${marca}` : marca
    document.title = full
    const url = window.location.origin + pathname
    const img = image ? new URL(image, window.location.origin).href : `${window.location.origin}/og-image.png`
    if (description) {
      setMeta('name', 'description', description)
      setMeta('property', 'og:description', description)
    }
    setMeta('property', 'og:title', full)
    setMeta('property', 'og:type', type)
    setMeta('property', 'og:url', url)
    setMeta('property', 'og:image', img)
    let link = document.head.querySelector('link[rel="canonical"]')
    if (!link) {
      link = document.createElement('link')
      link.rel = 'canonical'
      document.head.appendChild(link)
    }
    link.href = url
  }, [title, description, image, type, marca, pathname])
  return null
}
