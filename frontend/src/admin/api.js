// Cliente de la API admin. Cookie de sesión httpOnly + cabecera X-CSRF-Token (double submit).
export class AdminError extends Error {
  constructor(status, message, errores) {
    super(message)
    this.status = status
    this.errores = errores
  }
}

const csrf = () => document.cookie.split('; ').find((c) => c.startsWith('nexvora_csrf='))?.split('=')[1] || ''

export const sesionExpirada = new EventTarget()

export async function api(path, { method = 'GET', body, form } = {}) {
  const headers = { Accept: 'application/json' }
  let payload
  if (form) payload = form
  else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  if (method !== 'GET') headers['X-CSRF-Token'] = csrf()
  let res
  try {
    res = await fetch(path, { method, headers, body: payload, credentials: 'same-origin' })
  } catch {
    throw new AdminError(0, 'No hay conexión con el servidor.')
  }
  if (res.status === 204) return null
  let data = null
  try {
    data = await res.json()
  } catch {
    /* sin cuerpo */
  }
  if (!res.ok) {
    if (res.status === 401 && !path.startsWith('/api/auth/login')) sesionExpirada.dispatchEvent(new Event('expirada'))
    let msg = typeof data?.detail === 'string' ? data.detail : `Error ${res.status}`
    if (res.status === 422 && data?.errores?.length) {
      msg = data.errores.map((e) => `${e.campo ? e.campo + ': ' : ''}${e.mensaje}`).join(' · ')
    }
    if (res.status === 403) msg = 'La sesión no es válida para esta acción. Vuelve a iniciar sesión.'
    throw new AdminError(res.status, msg, data?.errores)
  }
  return data
}

export const get = (p) => api(p)
export const post = (p, body) => api(p, { method: 'POST', body })
export const patch = (p, body) => api(p, { method: 'PATCH', body })
export const put = (p, body) => api(p, { method: 'PUT', body })
export const del = (p) => api(p, { method: 'DELETE' })
