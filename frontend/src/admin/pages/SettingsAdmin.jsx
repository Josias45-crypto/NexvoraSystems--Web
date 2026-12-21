import { useEffect, useMemo, useState } from 'react'
import { Plus, RefreshCw, Trash2 } from 'lucide-react'
import { del, get, patch, post, put } from '../api.js'
import { Async, Btn, Field, Input, PageHeader, Textarea, Toggle, fechaHora, useLoad, useUi } from '../ui.jsx'

const DIAS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
const hhmm = (t) => (t || '').slice(0, 5)

function Seccion({ titulo, children }) {
  return <section className="card space-y-4 p-5 sm:p-6"><h2 className="text-lg font-bold">{titulo}</h2>{children}</section>
}

function Generales({ valores, onSaved }) {
  const ui = useUi()
  const inicial = useMemo(() => ({
    empresa_nombre: valores.empresa_nombre ?? '', empresa_descripcion: valores.empresa_descripcion ?? '', empresa_cobertura: valores.empresa_cobertura ?? '',
    empresa_formas_pago: valores.empresa_formas_pago ?? '',
    contacto_celular: valores.contacto_celular ?? '', contacto_whatsapp: valores.contacto_whatsapp ?? '', contacto_correo: valores.contacto_correo ?? '', contacto_ubicacion: valores.contacto_ubicacion ?? '',
    horario_atencion: valores.horario_atencion ?? '', horario_respuesta: valores.horario_respuesta ?? '',
    mostrar_igv: (valores.mostrar_igv ?? 'false') === 'true',
    precio_lanzamiento_activo: (valores.precio_lanzamiento_activo ?? 'false') === 'true',
    precio_lanzamiento_descuento: valores.precio_lanzamiento_descuento ?? '20',
    precio_lanzamiento_condicion: valores.precio_lanzamiento_condicion ?? '',
    rango_porcentaje: valores.rango_porcentaje ?? '15',
    openrouter_model: valores.openrouter_model ?? '',
  }), [valores])
  const [f, setF] = useState(inicial)
  const [g, setG] = useState(false)
  useEffect(() => setF(inicial), [inicial])
  const set = (k) => (e) => setF((x) => ({ ...x, [k]: e.target.value }))
  const sucio = JSON.stringify(f) !== JSON.stringify(inicial)

  async function guardar() {
    setG(true)
    const v = { ...f, mostrar_igv: String(f.mostrar_igv), precio_lanzamiento_activo: String(f.precio_lanzamiento_activo) }
    try { await put('/api/admin/settings', { valores: v }); ui.ok('Ajustes guardados'); onSaved() } catch (e) { ui.err(e) } finally { setG(false) }
  }
  return (
    <div className="space-y-5">
      <Seccion titulo="Contacto">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Celular (como se muestra)"><Input value={f.contacto_celular} onChange={set('contacto_celular')} inputMode="tel" maxLength={30} /></Field>
          <Field label="WhatsApp (solo dígitos con código de país)" hint="Ej. 51929201444"><Input value={f.contacto_whatsapp} onChange={set('contacto_whatsapp')} inputMode="numeric" maxLength={15} /></Field>
          <Field label="Correo"><Input type="email" value={f.contacto_correo} onChange={set('contacto_correo')} maxLength={150} /></Field>
          <Field label="Ubicación"><Input value={f.contacto_ubicacion} onChange={set('contacto_ubicacion')} maxLength={200} /></Field>
        </div>
      </Seccion>
      <Seccion titulo="Horario">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Horario de atención"><Input value={f.horario_atencion} onChange={set('horario_atencion')} /></Field>
          <Field label="Tiempo de respuesta"><Input value={f.horario_respuesta} onChange={set('horario_respuesta')} /></Field>
        </div>
      </Seccion>
      <Seccion titulo="Empresa">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Nombre"><Input value={f.empresa_nombre} onChange={set('empresa_nombre')} maxLength={100} /></Field>
          <Field label="Formas de pago"><Input value={f.empresa_formas_pago} onChange={set('empresa_formas_pago')} /></Field>
        </div>
        <Field label="Descripción"><Input value={f.empresa_descripcion} onChange={set('empresa_descripcion')} /></Field>
        <Field label="Cobertura"><Textarea value={f.empresa_cobertura} onChange={set('empresa_cobertura')} /></Field>
      </Seccion>
      <Seccion titulo="Cotización">
        <Field label="Rango de la cotización (±%)" hint="Entre 0 y 50. Ej. 15 da un rango de ±15%."><Input type="number" min="0" max="50" value={f.rango_porcentaje} onChange={set('rango_porcentaje')} className="input sm:max-w-[10rem]" /></Field>
        <Toggle label="Mostrar IGV" hint="Indica si los precios muestran IGV." checked={f.mostrar_igv} onChange={(v) => setF((x) => ({ ...x, mostrar_igv: v }))} />
        <Toggle label="Precio de lanzamiento activo" hint="Aplica un descuento a las cotizaciones." checked={f.precio_lanzamiento_activo} onChange={(v) => setF((x) => ({ ...x, precio_lanzamiento_activo: v }))} />
        <div className="grid gap-4 sm:grid-cols-[10rem_1fr]">
          <Field label="Descuento (%)" hint="0 a 90"><Input type="number" min="0" max="90" value={f.precio_lanzamiento_descuento} onChange={set('precio_lanzamiento_descuento')} /></Field>
          <Field label="Condición del lanzamiento"><Input value={f.precio_lanzamiento_condicion} onChange={set('precio_lanzamiento_condicion')} /></Field>
        </div>
      </Seccion>
      <Seccion titulo="Asistente de IA">
        <Field label="Modelo de OpenRouter" hint="Se usará en la fase del chat. Déjalo vacío para usar el predeterminado."><Input value={f.openrouter_model} onChange={set('openrouter_model')} maxLength={200} /></Field>
      </Seccion>
      <div className="sticky bottom-3 flex items-center justify-end gap-3 rounded-2xl bg-white/90 py-2 backdrop-blur">
        {sucio && <span className="text-sm font-medium text-amber-700">Cambios sin guardar</span>}
        <Btn onClick={guardar} loading={g} disabled={!sucio}>Guardar ajustes</Btn>
      </div>
    </div>
  )
}

/* ---------- Disponibilidad semanal ---------- */
function Disponibilidad() {
  const ui = useUi()
  const st = useLoad(() => get('/api/admin/availability'))
  const [filas, setFilas] = useState(null)
  const [g, setG] = useState(false)
  useEffect(() => {
    if (st.data) setFilas(st.data.map((r) => ({ id: r.id, dia: r.dia_semana, ini: hhmm(r.hora_inicio), fin: hhmm(r.hora_fin), min: r.minutos_por_cita })))
  }, [st.data])

  async function guardar() {
    for (const r of filas) {
      if (!r.ini || !r.fin || r.ini >= r.fin) return ui.err(new Error(`${DIAS[r.dia]}: la hora de inicio debe ser menor que la de fin.`))
      if (!(r.min >= 5 && r.min <= 480)) return ui.err(new Error(`${DIAS[r.dia]}: los minutos por cita deben estar entre 5 y 480.`))
    }
    setG(true)
    const ids = new Set(filas.filter((r) => r.id).map((r) => r.id))
    try {
      await Promise.all([
        ...st.data.filter((r) => !ids.has(r.id)).map((r) => del(`/api/admin/availability/${r.id}`)),
        ...filas.map((r) => {
          const body = { dia_semana: r.dia, hora_inicio: `${r.ini}:00`, hora_fin: `${r.fin}:00`, minutos_por_cita: Number(r.min) }
          return r.id ? patch(`/api/admin/availability/${r.id}`, body) : post('/api/admin/availability', body)
        }),
      ])
      ui.ok('Disponibilidad guardada')
      st.reload()
    } catch (e) { ui.err(e) } finally { setG(false) }
  }
  const upd = (i, k, v) => setFilas((a) => a.map((r, j) => (j === i ? { ...r, [k]: v } : r)))

  return (
    <Async state={st}>
      {() => filas && (
        <Seccion titulo="Disponibilidad semanal para citas">
          <div className="space-y-3">
            {DIAS.map((d, dia) => {
              const rows = filas.map((r, i) => ({ r, i })).filter(({ r }) => r.dia === dia)
              return (
                <div key={d} className="rounded-2xl border border-line p-3 sm:p-4">
                  <div className="flex items-center justify-between">
                    <p className="font-bold">{d}</p>
                    <Btn variant="ghost" className="min-h-9 px-3 py-1.5 text-sm" onClick={() => setFilas((a) => [...a, { id: null, dia, ini: '09:00', fin: '19:00', min: 30 }])}><Plus className="h-4 w-4" /> Horario</Btn>
                  </div>
                  {rows.length === 0 && <p className="mt-1 text-sm text-muted">No atiendes este día.</p>}
                  {rows.map(({ r, i }) => (
                    <div key={i} className="mt-2 grid grid-cols-[1fr_1fr_5rem_auto] items-end gap-2">
                      <Field label="Desde"><Input type="time" value={r.ini} onChange={(e) => upd(i, 'ini', e.target.value)} /></Field>
                      <Field label="Hasta"><Input type="time" value={r.fin} onChange={(e) => upd(i, 'fin', e.target.value)} /></Field>
                      <Field label="Min/cita"><Input type="number" min="5" max="480" value={r.min} onChange={(e) => upd(i, 'min', e.target.value)} /></Field>
                      <button type="button" aria-label="Quitar horario" onClick={() => setFilas((a) => a.filter((_, j) => j !== i))} className="mb-1 rounded-lg p-2.5 text-red-600 hover:bg-red-50"><Trash2 className="h-4 w-4" /></button>
                    </div>
                  ))}
                </div>
              )
            })}
          </div>
          <div className="flex justify-end"><Btn onClick={guardar} loading={g}>Guardar disponibilidad</Btn></div>
        </Seccion>
      )}
    </Async>
  )
}

/* ---------- Reconstruir sitio ---------- */
function SitioWeb() {
  const ui = useUi()
  const [e, setE] = useState(null)
  const [enviando, setEnviando] = useState(false)
  const corriendo = enviando || e?.construyendo

  const cargar = () => get('/api/admin/site/build').then(setE).catch(() => {})
  useEffect(() => { cargar() }, [])
  useEffect(() => {
    if (!e?.construyendo) return undefined
    const t = setInterval(cargar, 3000)
    return () => clearInterval(t)
  }, [e?.construyendo])

  async function reconstruir() {
    setEnviando(true)
    try { setE(await post('/api/admin/site/build', {})); ui.ok('Reconstrucción iniciada') } catch (x) { ui.err(x) } finally { setEnviando(false) }
  }
  const utc = (f) => fechaHora(f.endsWith('Z') || f.includes('+') ? f : f + 'Z')
  return (
    <Seccion titulo="Sitio web">
      <p className="text-sm text-muted">Las páginas públicas se guardan ya armadas (para buscadores y rapidez). Tras editar servicios, textos o novedades, reconstruye el sitio para actualizarlas y el mapa del sitio. Tarda un par de minutos y la web sigue funcionando mientras tanto.</p>
      <div className="flex flex-wrap items-center gap-3">
        <Btn onClick={reconstruir} loading={corriendo} disabled={corriendo}><RefreshCw className="h-4 w-4" /> {corriendo ? 'Reconstruyendo…' : 'Reconstruir sitio'}</Btn>
        {e && !e.construyendo && e.estado === 'ok' && <span className="text-sm font-medium text-emerald-700">Última reconstrucción correcta: {utc(e.fin)}{e.segundos ? ` (${e.segundos} s)` : ''}</span>}
        {e && !e.construyendo && e.estado === 'error' && <span className="text-sm font-medium text-red-700">Falló el {e.fin ? utc(e.fin) : 'último intento'}</span>}
        {e && !e.construyendo && e.estado === 'inactivo' && <span className="text-sm text-muted">Aún no se ha reconstruido desde el panel.</span>}
        {e?.construyendo && <span className="text-sm text-muted">En curso desde {e.inicio ? utc(e.inicio) : 'hace un momento'}…</span>}
      </div>
      {e && !e.sitio_listo && !e.construyendo && <p className="text-sm font-medium text-amber-700">No hay un build del sitio en el servidor.</p>}
      {e?.estado === 'error' && !e.construyendo && e.mensaje && <pre className="max-h-48 overflow-auto whitespace-pre-wrap rounded-xl bg-red-50 p-3 text-xs text-red-800">{e.mensaje}</pre>}
    </Seccion>
  )
}

function Actividad() {
  const st = useLoad(() => get('/api/admin/audit?limit=30'))
  return (
    <Async state={st}>
      {(rows) => (
        <Seccion titulo="Actividad reciente">
          <p className="text-sm text-muted">Inicios de sesión y cambios realizados en el panel.</p>
          <ul className="divide-y divide-line text-sm">
            {rows.map((a) => (
              <li key={a.id} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-0.5 py-2">
                <span><strong>{a.accion.replace('_', ' ')}</strong> {a.entidad && `· ${a.entidad}`} {a.entidad_id && `#${a.entidad_id}`} <span className="text-muted">· {a.usuario}</span></span>
                <span className="text-xs text-muted">{fechaHora(a.fecha.endsWith('Z') ? a.fecha : a.fecha + 'Z')} · {a.ip}</span>
              </li>
            ))}
          </ul>
        </Seccion>
      )}
    </Async>
  )
}

export default function SettingsAdmin() {
  const st = useLoad(async () => Object.fromEntries((await get('/api/admin/settings')).map((s) => [s.clave, s.valor])))
  return (
    <>
      <PageHeader title="Ajustes" subtitle="Contacto, horario, cotización y disponibilidad" />
      <div className="space-y-6">
        <Async state={st}>{(v) => <Generales valores={v} onSaved={st.reload} />}</Async>
        <Disponibilidad />
        <SitioWeb />
        <Actividad />
      </div>
    </>
  )
}
