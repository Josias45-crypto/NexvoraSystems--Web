import { useEffect, useState } from 'react'

const cache = new Map()
// Rutas cuyos datos vinieron incrustados en el HTML pre-renderizado: se revalidan una vez al cargar.
const precargadas = new Set()

/** Lee los datos que el pre-renderizado dejó en <script type="application/json" id="nx-preload">. */
export function cargarPrecarga() {
  try {
    const el = document.getElementById('nx-preload')
    const datos = el ? JSON.parse(el.textContent || '{}') : {}
    for (const [ruta, valor] of Object.entries(datos)) {
      cache.set(ruta, valor)
      precargadas.add(ruta)
    }
  } catch {
    /* sin precarga: la app carga todo desde la API como siempre */
  }
}

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

const revalidando = new Map()
function revalidar(path) {
  if (!revalidando.has(path)) {
    revalidando.set(
      path,
      fetch(path, { headers: { Accept: 'application/json' } })
        .then((r) => (r.ok ? r.json() : Promise.reject(new ApiError(r.status, `Error ${r.status}`))))
        .then((data) => {
          cache.set(path, data)
          return data
        }),
    )
  }
  return revalidando.get(path)
}

export async function apiGet(path) {
  if (cache.has(path)) return cache.get(path)
  const res = await fetch(path, { headers: { Accept: 'application/json' } })
  if (!res.ok) throw new ApiError(res.status, `Error ${res.status}`)
  const data = await res.json()
  cache.set(path, data)
  return data
}

/** Carga JSON desde la API (con caché en memoria por ruta). */
export function useApi(path) {
  const [state, setState] = useState(() => ({
    data: path && cache.has(path) ? cache.get(path) : null,
    error: null,
    loading: Boolean(path) && !cache.has(path),
  }))

  useEffect(() => {
    if (!path) return
    let alive = true
    if (cache.has(path)) {
      setState({ data: cache.get(path), error: null, loading: false })
      if (precargadas.has(path)) {
        // El HTML pudo generarse antes de un cambio en el panel: se pide el dato fresco una vez (compartido).
        revalidar(path)
          .then((data) => alive && setState((s) => (JSON.stringify(s.data) === JSON.stringify(data) ? s : { data, error: null, loading: false })))
          .catch(() => {})
      }
      return () => {
        alive = false
      }
    }
    setState({ data: null, error: null, loading: true })
    apiGet(path)
      .then((data) => alive && setState({ data, error: null, loading: false }))
      .catch((error) => alive && setState({ data: null, error, loading: false }))
    return () => {
      alive = false
    }
  }, [path])

  return state
}
