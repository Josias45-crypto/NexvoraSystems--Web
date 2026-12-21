import { SITE_URL } from './siteUrl.js'

const abs = (u) => (u ? new URL(u, SITE_URL).href : undefined)
const limpio = (o) => JSON.parse(JSON.stringify(o)) // quita undefined

// Zonas de atención reales del negocio (ver empresa_cobertura).
const ZONAS = [
  { '@type': 'City', name: 'Huánuco' },
  { '@type': 'City', name: 'Tocache' },
  { '@type': 'Country', name: 'Perú' },
]

const organizacion = (site) => ({
  '@type': 'Organization',
  name: site.empresa?.nombre || 'Nexvora Systems',
  url: SITE_URL,
  logo: abs('/logo-512.png'),
})

/** Inicio: negocio local de desarrollo de software con sus zonas de servicio. */
export function negocioLocal(site) {
  const tel = site.contacto?.whatsapp ? `+${site.contacto.whatsapp}` : undefined
  return limpio({
    '@context': 'https://schema.org',
    '@type': 'LocalBusiness',
    '@id': `${SITE_URL}/#negocio`,
    name: site.empresa?.nombre || 'Nexvora Systems',
    description: site.empresa?.descripcion,
    url: SITE_URL,
    logo: abs('/logo-512.png'),
    image: abs('/og-image.png'),
    telephone: tel,
    email: site.contacto?.correo || undefined,
    address: { '@type': 'PostalAddress', addressLocality: 'Huánuco', addressCountry: 'PE' },
    areaServed: ZONAS,
    knowsAbout: ['Desarrollo de software', 'Asistentes de IA', 'Bots de WhatsApp', 'Automatización', 'Software a medida'],
    makesOffer: (site.servicios || []).map((s) => ({ '@type': 'Offer', itemOffered: { '@type': 'Service', name: s.nombre } })),
  })
}

/** Detalle de servicio: Service con precio "desde". */
export function servicio(s, site) {
  const precio = s.precio_unico ?? s.precio_mensual
  return limpio({
    '@context': 'https://schema.org',
    '@type': 'Service',
    name: s.nombre,
    description: s.descripcion,
    url: `${SITE_URL}/servicios/${s.slug}`,
    serviceType: 'Desarrollo de software',
    provider: { ...organizacion(site), '@type': 'LocalBusiness', '@id': `${SITE_URL}/#negocio` },
    areaServed: ZONAS,
    offers:
      precio != null
        ? {
            '@type': 'Offer',
            priceCurrency: 'PEN',
            price: precio,
            priceSpecification: { '@type': 'PriceSpecification', priceCurrency: 'PEN', minPrice: precio },
            description: s.nota_precio || 'Precio base desde; el precio final se define en el diagnóstico gratuito.',
          }
        : undefined,
  })
}

/** Novedad: BlogPosting. Las novedades no tienen autor propio: firma la empresa. */
export function articulo(p, site) {
  const org = organizacion(site)
  return limpio({
    '@context': 'https://schema.org',
    '@type': 'BlogPosting',
    headline: p.titulo,
    description: p.resumen || undefined,
    datePublished: p.fecha || undefined,
    image: abs(p.imagen_url) || abs('/og-image.png'),
    mainEntityOfPage: `${SITE_URL}/novedades/${p.slug}`,
    inLanguage: 'es-PE',
    author: org,
    publisher: org,
  })
}
