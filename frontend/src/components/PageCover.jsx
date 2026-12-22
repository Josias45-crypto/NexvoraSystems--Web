import { useEffect, useRef, useState } from 'react'
import { useSite } from '../lib/site.jsx'

/** Tiempo que se muestra cada imagen del carrusel. */
export const SEGUNDOS_POR_IMAGEN = 5

/** Orden del carrusel; las ranuras portada_* que no estén aquí van al final, en orden alfabético. */
const ORDEN = [
  'portada_inicio',
  'portada_nosotros',
  'portada_contacto',
  'portada_novedades',
  'portada_productos',
  'portada_servicio',
  'portada_articulo',
]

/** URLs de todas las portadas disponibles, empezando por `inicio` (o la siguiente que exista). */
function portadasDesde(portadas, inicio) {
  const extras = Object.keys(portadas)
    .filter((uso) => uso.startsWith('portada_') && !ORDEN.includes(uso))
    .sort()
  const usos = [...ORDEN, ...extras]
  const i = Math.max(0, usos.indexOf(inicio))
  const urls = [...usos.slice(i), ...usos.slice(0, i)].map((uso) => portadas[uso]).filter(Boolean)
  return [...new Set(urls)]
}

/** true solo en el navegador, con la pestaña visible y sin prefers-reduced-motion. */
function useAnimacion() {
  const [estado, setEstado] = useState({ movimiento: false, visible: false })
  useEffect(() => {
    const reducir = window.matchMedia('(prefers-reduced-motion: reduce)')
    const leer = () => setEstado({ movimiento: !reducir.matches, visible: !document.hidden })
    leer()
    reducir.addEventListener('change', leer)
    document.addEventListener('visibilitychange', leer)
    return () => {
      reducir.removeEventListener('change', leer)
      document.removeEventListener('visibilitychange', leer)
    }
  }, [])
  return estado
}

/**
 * Imágenes de fondo con fundido. El primer render (y el pre-renderizado) solo lleva la primera; cada una de las
 * siguientes se monta cuando la anterior ya está en pantalla, así se descarga antes de que le toque salir.
 */
function Carrusel({ urls }) {
  const { movimiento, visible } = useAnimacion()
  const [activa, setActiva] = useState(0)
  const [montadas, setMontadas] = useState(1)
  const [primeraLista, setPrimeraLista] = useState(false)
  const imagenes = useRef([])
  const actual = movimiento ? activa : 0

  // Con HTML pre-renderizado la primera puede haber cargado antes de que React escuche onLoad.
  useEffect(() => {
    if (imagenes.current[0]?.complete) setPrimeraLista(true)
  }, [])

  useEffect(() => {
    if (!movimiento || !primeraLista || urls.length < 2) return
    setMontadas((n) => Math.max(n, Math.min(urls.length, activa + 2)))
    if (!visible) return
    let espera
    const avanzar = (paso) => {
      const siguiente = (activa + paso) % urls.length
      if (siguiente === activa) return
      const img = imagenes.current[siguiente]
      if (img?.complete && img.naturalWidth > 0) return setActiva(siguiente)
      if (img?.complete) {
        // no se pudo cargar: se salta
        setMontadas((n) => Math.max(n, Math.min(urls.length, siguiente + 2)))
        espera = setTimeout(avanzar, 100, paso + 1)
      } else espera = setTimeout(avanzar, 500, paso)
    }
    espera = setTimeout(avanzar, SEGUNDOS_POR_IMAGEN * 1000, 1)
    return () => clearTimeout(espera)
  }, [movimiento, visible, primeraLista, activa, urls.length])

  return urls.slice(0, montadas).map((url, i) => (
    <img
      key={url}
      ref={(el) => (imagenes.current[i] = el)}
      src={url}
      alt=""
      aria-hidden="true"
      width="2100"
      height="900"
      decoding="async"
      fetchPriority={i === 0 ? 'high' : 'low'}
      onLoad={i === 0 ? () => setPrimeraLista(true) : undefined}
      onError={i === 0 ? () => setPrimeraLista(true) : undefined}
      className={`absolute inset-0 h-full w-full object-cover object-center transition-opacity duration-1000 motion-reduce:transition-none ${
        i === actual ? 'opacity-100' : 'opacity-0'
      }`}
    />
  ))
}

// Capa azul marino sobre la imagen: deja la foto suave y garantiza el contraste del texto blanco.
const CAPAS = {
  centro: 'bg-gradient-to-b from-navy/93 via-navy/91 to-navy/94 sm:from-navy/90 sm:via-navy/84 sm:to-navy/92',
  izquierda: 'bg-gradient-to-b from-navy/93 via-navy/91 to-navy/94 lg:bg-gradient-to-r lg:from-navy/94 lg:via-navy/84 lg:to-navy/65',
}

/**
 * Portada azul marino de una página, con carrusel de las imágenes de portada detrás.
 * - `inicio`: uso (portada_<página>) con el que empieza. Sin `inicio`: franja azul lisa, sin imágenes.
 * - `lado`: "izquierda" si el texto va alineado a la izquierda (en escritorio se ve más la foto a la derecha).
 * El contenido va en blanco; sin imágenes queda azul marino con la cuadrícula.
 */
export default function PageCover({ inicio, lado = 'centro', children, className = '', innerClassName = 'py-16 sm:py-20' }) {
  const { site } = useSite()
  const urls = inicio ? portadasDesde(site.portadas || {}, inicio) : []
  return (
    <section className={`sobre-azul relative isolate overflow-hidden bg-navy text-white ${className}`}>
      <div className="pointer-events-none absolute inset-0 -z-10" aria-hidden="true">
        {urls.length > 0 && (
          <>
            <Carrusel key={urls.join('|')} urls={urls} />
            <div className={`absolute inset-0 ${CAPAS[lado]}`} />
          </>
        )}
        <div className="absolute -left-24 -top-24 h-72 w-72 rounded-full bg-brand/30 blur-3xl" />
        <div className="absolute -bottom-24 -right-16 h-72 w-72 rounded-full bg-cyan/20 blur-3xl" />
        <div className="bg-grid-light absolute inset-0" />
      </div>
      <div className={`container-nx relative ${innerClassName}`}>{children}</div>
    </section>
  )
}
