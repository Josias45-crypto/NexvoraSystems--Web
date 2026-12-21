import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import { AlertCircle, ArrowDown, ArrowUp, CheckCircle2, Loader2, Plus, Trash2, X } from 'lucide-react'

/* ---------- Avisos (toasts) y confirmación ---------- */
const UiCtx = createContext(null)
export const useUi = () => useContext(UiCtx)

export function UiProvider({ children }) {
  const [toasts, setToasts] = useState([])
  const [dlg, setDlg] = useState(null)
  const id = useRef(0)

  const push = useCallback((tipo, msg) => {
    const n = ++id.current
    setToasts((t) => [...t, { n, tipo, msg }])
    setTimeout(() => setToasts((t) => t.filter((x) => x.n !== n)), tipo === 'err' ? 7000 : 3500)
  }, [])

  const confirm = useCallback(
    (mensaje, { titulo = '¿Estás seguro?', boton = 'Eliminar', peligro = true } = {}) =>
      new Promise((resolve) => setDlg({ mensaje, titulo, boton, peligro, resolve })),
    [],
  )
  const cerrar = (v) => {
    dlg?.resolve(v)
    setDlg(null)
  }

  useEffect(() => {
    if (!dlg) return
    const onKey = (e) => e.key === 'Escape' && cerrar(false)
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  })

  const value = { ok: (m) => push('ok', m), err: (e) => push('err', e?.message || String(e)), confirm }
  return (
    <UiCtx.Provider value={value}>
      {children}
      <div className="pointer-events-none fixed inset-x-0 top-3 z-[70] flex flex-col items-center gap-2 px-3" aria-live="polite">
        {toasts.map((t) => (
          <div
            key={t.n}
            role={t.tipo === 'err' ? 'alert' : 'status'}
            className={`pointer-events-auto flex max-w-md items-start gap-2.5 rounded-xl px-4 py-3 text-sm font-medium shadow-lg ${
              t.tipo === 'err' ? 'bg-red-600 text-white' : 'bg-navy text-white'
            }`}
          >
            {t.tipo === 'err' ? <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" /> : <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-cyan" />}
            <span className="break-words">{t.msg}</span>
          </div>
        ))}
      </div>
      {dlg && (
        <div className="fixed inset-0 z-[80] flex items-end justify-center bg-navy/50 p-4 sm:items-center" onClick={() => cerrar(false)}>
          <div role="alertdialog" aria-modal="true" aria-labelledby="dlg-t" className="card w-full max-w-sm p-6" onClick={(e) => e.stopPropagation()}>
            <h2 id="dlg-t" className="text-lg font-bold">{dlg.titulo}</h2>
            <p className="mt-2 text-muted">{dlg.mensaje}</p>
            <div className="mt-6 flex justify-end gap-2">
              <button type="button" className="btn btn-secondary min-h-10 px-4 py-2" onClick={() => cerrar(false)} autoFocus>
                Cancelar
              </button>
              <button
                type="button"
                className={`btn min-h-10 px-4 py-2 text-white ${dlg.peligro ? 'bg-red-600 hover:bg-red-700' : 'bg-brand hover:bg-brand-dark'}`}
                onClick={() => cerrar(true)}
              >
                {dlg.boton}
              </button>
            </div>
          </div>
        </div>
      )}
    </UiCtx.Provider>
  )
}

/* ---------- Carga de datos ---------- */
export function useLoad(fn, deps = []) {
  const [state, setState] = useState({ data: null, error: null, loading: true })
  const [n, setN] = useState(0)
  useEffect(() => {
    let vivo = true
    setState((s) => ({ ...s, loading: true, error: null }))
    fn()
      .then((data) => vivo && setState({ data, error: null, loading: false }))
      .catch((error) => vivo && setState({ data: null, error, loading: false }))
    return () => {
      vivo = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, n])
  return { ...state, reload: () => setN((x) => x + 1) }
}

/* ---------- Piezas visuales ---------- */
export function Spinner({ className = 'h-5 w-5' }) {
  return <Loader2 className={`animate-spin ${className}`} aria-hidden="true" />
}

export function Loading() {
  return (
    <div className="flex items-center justify-center gap-2 py-16 text-muted" role="status">
      <Spinner /> Cargando…
    </div>
  )
}

export function LoadError({ error, onRetry }) {
  return (
    <div className="card flex flex-col items-center gap-3 p-8 text-center" role="alert">
      <AlertCircle className="h-8 w-8 text-red-600" />
      <p className="font-semibold">{error?.message || 'No se pudo cargar.'}</p>
      {onRetry && (
        <button type="button" className="btn btn-secondary min-h-10" onClick={onRetry}>
          Reintentar
        </button>
      )}
    </div>
  )
}

export function Async({ state, children }) {
  if (state.loading && !state.data) return <Loading />
  if (state.error) return <LoadError error={state.error} onRetry={state.reload} />
  return children(state.data)
}

export function PageHeader({ title, subtitle, children }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">{title}</h1>
        {subtitle && <p className="mt-1 text-muted">{subtitle}</p>}
      </div>
      {children && <div className="flex flex-wrap gap-2">{children}</div>}
    </div>
  )
}

export function Btn({ children, loading, variant = 'primary', className = '', ...rest }) {
  const v = {
    primary: 'btn btn-primary',
    secondary: 'btn btn-secondary',
    danger: 'btn border border-red-200 bg-white text-red-600 hover:bg-red-50',
    ghost: 'btn text-navy hover:bg-mist',
  }[variant]
  return (
    <button type="button" disabled={loading || rest.disabled} className={`${v} min-h-11 px-4 py-2.5 disabled:opacity-60 ${className}`} {...rest}>
      {loading && <Spinner className="h-4 w-4" />}
      {children}
    </button>
  )
}

export function Field({ label, hint, children, className = '' }) {
  return (
    <label className={`block ${className}`}>
      <span className="mb-1.5 block text-sm font-semibold">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-xs text-muted">{hint}</span>}
    </label>
  )
}

export function Input(props) {
  return <input className="input" {...props} />
}
export function Textarea({ rows = 3, ...props }) {
  return <textarea rows={rows} className="input" {...props} />
}
export function Select({ children, ...props }) {
  return (
    <select className="input" {...props}>
      {children}
    </select>
  )
}

export function Toggle({ checked, onChange, label, hint }) {
  return (
    <div className="flex items-start justify-between gap-4">
      <div>
        <p className="text-sm font-semibold">{label}</p>
        {hint && <p className="text-xs text-muted">{hint}</p>}
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        aria-label={label}
        onClick={() => onChange(!checked)}
        className={`relative mt-0.5 h-7 w-12 shrink-0 rounded-full transition ${checked ? 'bg-brand' : 'bg-slate-300'}`}
      >
        <span className={`absolute top-0.5 h-6 w-6 rounded-full bg-white shadow transition-all ${checked ? 'left-[22px]' : 'left-0.5'}`} />
      </button>
    </div>
  )
}

export function Badge({ children, tone = 'gray' }) {
  const t = {
    gray: 'bg-slate-100 text-slate-700',
    blue: 'bg-blue-50 text-brand',
    green: 'bg-emerald-50 text-emerald-700',
    amber: 'bg-amber-50 text-amber-700',
    red: 'bg-red-50 text-red-700',
  }[tone]
  return <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ${t}`}>{children}</span>
}

export function Modal({ title, onClose, children, wide }) {
  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose()
    document.addEventListener('keydown', onKey)
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', onKey)
      document.body.style.overflow = ''
    }
  }, [onClose])
  return (
    <div className="fixed inset-0 z-[60] flex items-end justify-center bg-navy/50 sm:items-center sm:p-4" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onClick={(e) => e.stopPropagation()}
        className={`flex max-h-[92dvh] w-full flex-col rounded-t-3xl bg-white shadow-2xl sm:rounded-3xl ${wide ? 'max-w-3xl' : 'max-w-xl'}`}
      >
        <div className="flex items-center justify-between border-b border-line px-5 py-4">
          <h2 className="text-lg font-bold">{title}</h2>
          <button type="button" onClick={onClose} aria-label="Cerrar" className="rounded-lg p-2 hover:bg-mist">
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="overflow-y-auto p-5">{children}</div>
      </div>
    </div>
  )
}

/* ---------- Editor de listas (filas con campos; sin "|" a la vista) ---------- */
export function ListEditor({ columns, rows, onChange, addLabel = 'Agregar', max = 30, orderable = true }) {
  const set = (i, c, v) => onChange(rows.map((r, k) => (k === i ? r.map((x, j) => (j === c ? v : x)) : r)))
  const mover = (i, d) => {
    const j = i + d
    if (j < 0 || j >= rows.length) return
    const n = [...rows]
    ;[n[i], n[j]] = [n[j], n[i]]
    onChange(n)
  }
  return (
    <div className="space-y-3">
      {rows.map((r, i) => (
        <div key={i} className="rounded-2xl border border-line bg-mist/60 p-3 sm:p-4">
          <div className="grid gap-3 sm:grid-cols-2">
            {columns.map((col, c) => (
              <label key={c} className={`block ${col.wide || col.type === 'textarea' ? 'sm:col-span-2' : ''}`}>
                <span className="mb-1 block text-xs font-semibold text-muted">{col.label}</span>
                {col.type === 'textarea' ? (
                  <Textarea rows={col.rows || 2} value={r[c] ?? ''} onChange={(e) => set(i, c, e.target.value)} placeholder={col.placeholder} />
                ) : col.type === 'select' ? (
                  <Select value={r[c] ?? ''} onChange={(e) => set(i, c, e.target.value)}>
                    {col.options.map(([v, l]) => (
                      <option key={v} value={v}>
                        {l}
                      </option>
                    ))}
                  </Select>
                ) : (
                  <Input value={r[c] ?? ''} onChange={(e) => set(i, c, e.target.value)} placeholder={col.placeholder} />
                )}
              </label>
            ))}
          </div>
          <div className="mt-3 flex items-center justify-between">
            <span className="text-xs font-medium text-muted">#{i + 1}</span>
            <div className="flex gap-1">
              {orderable && (
                <>
                  <button type="button" aria-label="Subir" disabled={i === 0} onClick={() => mover(i, -1)} className="rounded-lg p-2 hover:bg-white disabled:opacity-30">
                    <ArrowUp className="h-4 w-4" />
                  </button>
                  <button type="button" aria-label="Bajar" disabled={i === rows.length - 1} onClick={() => mover(i, 1)} className="rounded-lg p-2 hover:bg-white disabled:opacity-30">
                    <ArrowDown className="h-4 w-4" />
                  </button>
                </>
              )}
              <button type="button" aria-label="Quitar" onClick={() => onChange(rows.filter((_, k) => k !== i))} className="rounded-lg p-2 text-red-600 hover:bg-white">
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      ))}
      {rows.length < max && (
        <Btn variant="secondary" onClick={() => onChange([...rows, columns.map((c) => (c.type === 'select' ? c.options[0][0] : ''))])}>
          <Plus className="h-4 w-4" /> {addLabel}
        </Btn>
      )}
    </div>
  )
}

/* ---------- Conversión lista <-> texto del backend (el usuario nunca ve "|") ---------- */
const limpio = (s) => String(s ?? '').replace(/\|/g, '/').replace(/[\r\n]+/g, ' ').trim()

export function listaAFilas(texto, ncols) {
  return (texto || '')
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean)
    .map((l) => {
      const c = l.split('|').map((x) => x.trim())
      while (c.length < ncols) c.push('')
      return c.slice(0, ncols)
    })
}
export function filasALista(filas) {
  return filas
    .map((r) => r.map(limpio))
    .filter((r) => r.some(Boolean))
    .map((r) => r.join(' | '))
    .join('\n')
}
export const parrafosAFilas = (t) => (t || '').split(/\n\s*\n/).map((p) => [p.trim()]).filter((r) => r[0])
export const filasAParrafos = (f) => f.map((r) => String(r[0] ?? '').trim()).filter(Boolean).join('\n\n')

export const slugify = (s) =>
  s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 150)

export const fechaHora = (iso) =>
  iso ? new Date(iso).toLocaleString('es-PE', { dateStyle: 'medium', timeStyle: 'short' }) : ''
