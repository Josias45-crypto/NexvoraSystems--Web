/** S/2,200 — precios en soles, enteros. */
export function soles(n) {
  if (n === null || n === undefined || n === '') return ''
  return `S/${Number(n).toLocaleString('en-US', { maximumFractionDigits: 0 })}`
}

export function fecha(iso) {
  if (!iso) return ''
  // La API manda la fecha en UTC sin zona; se fija UTC y zona de Perú para que el HTML pre-renderizado
  // y el navegador del visitante (cualquier zona horaria) muestren lo mismo.
  const d = new Date(/(Z|[+-]\d\d:?\d\d)$/.test(iso) ? iso : `${iso}Z`)
  if (Number.isNaN(d.getTime())) return ''
  return d.toLocaleDateString('es-PE', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'America/Lima' })
}

/**
 * Convierte un texto de lista del panel en arreglo de campos.
 * Formato: un elemento por línea; campos separados por " | ".
 */
export function lista(texto) {
  return (texto || '')
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean)
    .map((l) => l.split('|').map((c) => c.trim()))
}

/** Párrafos separados por línea en blanco. */
export function parrafos(texto) {
  return (texto || '')
    .split(/\n\s*\n/)
    .map((p) => p.trim())
    .filter(Boolean)
}

/** Elementos de "incluye_basico": separados por comas o líneas; quita el punto final. */
export function items(texto) {
  return (texto || '')
    .replace(/\.$/, '')
    .split(/\n|,(?![^(]*\))/)
    .map((s) => s.trim().replace(/\.$/, ''))
    .filter(Boolean)
    .map((s) => s.charAt(0).toUpperCase() + s.slice(1))
}

export function whatsappUrl(numero, mensaje = '') {
  const n = String(numero || '').replace(/\D/g, '')
  if (!n) return null
  return `https://wa.me/${n}${mensaje ? `?text=${encodeURIComponent(mensaje)}` : ''}`
}

export function iniciales(nombre) {
  return (nombre || '')
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0].toUpperCase())
    .join('')
}

/** Slug sin tildes ("Caja y stock a ojo" → "caja-y-stock-a-ojo"): une un título con su ranura de imagen. */
export function slugify(texto) {
  return (texto || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
}

/** Solo enlaces internos ("/ruta" o "/ruta#ancla"); cualquier otra cosa se descarta. */
export function enlaceInterno(destino) {
  const d = (destino || '').trim()
  return /^\/(?!\/)[\w\-./#?=&%]*$/.test(d) ? d : ''
}
