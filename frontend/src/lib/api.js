import { useEffect, useState } from 'react'

const cache = new Map()

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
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
      return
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
