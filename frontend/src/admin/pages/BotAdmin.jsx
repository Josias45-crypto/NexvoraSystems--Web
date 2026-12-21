import { useMemo, useState } from 'react'
import { ArrowDown, ArrowUp, Calculator, Plus, Trash2 } from 'lucide-react'
import { del, get, patch, post } from '../api.js'
import { Async, Badge, Btn, Field, Input, PageHeader, Select, Textarea, Toggle, useLoad, useUi } from '../ui.jsx'

const NOMBRES = {
  empresa: 'Empresa', fundador: 'Fundador', contacto: 'Contacto', horario: 'Horario', precios: 'Precios', proceso: 'Proceso',
  plazos: 'Plazos', pagos: 'Formas de pago', comprobante: 'Comprobante', reglas_bot: 'Reglas del bot',
}
const nombreCat = (c) => NOMBRES[c] || c.replace(/_/g, ' ')
const normCat = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '')

function Entrada({ e, categorias, onChanged, onCancel, onMover, primero, ultimo }) {
  const ui = useUi()
  const nuevo = !e.id
  const [f, setF] = useState(e)
  const [nuevaCat, setNuevaCat] = useState('')
  const [g, setG] = useState(false)
  const [abierto, setAbierto] = useState(nuevo)
  const sucio = nuevo || JSON.stringify(f) !== JSON.stringify(e)
  const cat = f.categoria === '__nueva' ? normCat(nuevaCat) : f.categoria

  async function guardar() {
    setG(true)
    const body = { categoria: cat, titulo: f.titulo.trim(), contenido: f.contenido.trim(), activo: f.activo, orden: Number(f.orden) || 0 }
    try {
      if (nuevo) await post('/api/admin/knowledge', body); else await patch(`/api/admin/knowledge/${e.id}`, body)
      ui.ok('Guardado'); onChanged()
    } catch (err) { ui.err(err) } finally { setG(false) }
  }
  async function borrar() {
    if (!(await ui.confirm(`Se eliminará "${e.titulo}". Si solo quieres que el bot no lo use, desactívalo.`))) return
    try { await del(`/api/admin/knowledge/${e.id}`); ui.ok('Eliminado'); onChanged() } catch (err) { ui.err(err) }
  }
  return (
    <div className={`card overflow-hidden ${!f.activo ? 'opacity-75' : ''}`}>
      <div className="flex items-center gap-2 p-3 sm:p-4">
        <button type="button" onClick={() => setAbierto(!abierto)} aria-expanded={abierto} className="min-w-0 flex-1 text-left">
          <span className="block truncate font-bold">{nuevo ? 'Nueva entrada' : e.titulo}</span>
          {!abierto && <span className="line-clamp-1 text-sm text-muted">{e.contenido}</span>}
        </button>
        {!e.activo && !nuevo && <Badge>Desactivada</Badge>}
        {!nuevo && onMover && (
          <div className="flex">
            <button type="button" aria-label="Subir" disabled={primero} onClick={() => onMover(-1)} className="rounded-lg p-2 hover:bg-mist disabled:opacity-30"><ArrowUp className="h-4 w-4" /></button>
            <button type="button" aria-label="Bajar" disabled={ultimo} onClick={() => onMover(1)} className="rounded-lg p-2 hover:bg-mist disabled:opacity-30"><ArrowDown className="h-4 w-4" /></button>
          </div>
        )}
      </div>
      {abierto && (
        <div className="space-y-4 border-t border-line p-4 sm:p-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Título"><Input value={f.titulo} onChange={(ev) => setF({ ...f, titulo: ev.target.value })} maxLength={200} /></Field>
            <Field label="Categoría">
              <Select value={f.categoria} onChange={(ev) => setF({ ...f, categoria: ev.target.value })}>
                {categorias.map((c) => <option key={c} value={c}>{nombreCat(c)}</option>)}
                <option value="__nueva">+ Nueva categoría…</option>
              </Select>
            </Field>
          </div>
          {f.categoria === '__nueva' && <Field label="Nombre de la nueva categoría" hint="Se guarda en minúsculas y con guiones bajos."><Input value={nuevaCat} onChange={(ev) => setNuevaCat(ev.target.value)} maxLength={80} /></Field>}
          <Field label="Contenido"><Textarea rows={5} value={f.contenido} onChange={(ev) => setF({ ...f, contenido: ev.target.value })} maxLength={10000} /></Field>
          <Toggle label="Activa (el bot la usa)" checked={f.activo} onChange={(v) => setF({ ...f, activo: v })} />
          <div className="flex flex-wrap justify-between gap-2 border-t border-line pt-4">
            {nuevo ? <Btn variant="ghost" onClick={onCancel}>Cancelar</Btn> : <Btn variant="danger" onClick={borrar}><Trash2 className="h-4 w-4" /> Eliminar</Btn>}
            <Btn onClick={guardar} loading={g} disabled={!sucio || !cat || !f.titulo.trim() || !f.contenido.trim()}>Guardar</Btn>
          </div>
        </div>
      )}
    </div>
  )
}

function Conocimiento() {
  const ui = useUi()
  const [cat, setCat] = useState('reglas_bot')
  const [nuevo, setNuevo] = useState(false)
  const st = useLoad(() => get('/api/admin/knowledge'))
  async function mover(lista, i, d) {
    const j = i + d
    const n = [...lista]
    ;[n[i], n[j]] = [n[j], n[i]]
    try {
      await Promise.all(n.map((x, k) => (x.orden !== k + 1 ? patch(`/api/admin/knowledge/${x.id}`, { orden: k + 1 }) : null)))
      st.reload()
    } catch (e) { ui.err(e) }
  }
  return (
    <Async state={st}>
      {(todas) => {
        const categorias = [...new Set([...todas.map((e) => e.categoria), 'reglas_bot'])].sort()
        const lista = todas.filter((e) => e.categoria === cat).sort((a, b) => a.orden - b.orden || a.id - b.id)
        return (
          <>
            <div className="mb-4 flex gap-2 overflow-x-auto pb-2" role="tablist" aria-label="Categorías">
              {categorias.map((c) => (
                <button key={c} type="button" role="tab" aria-selected={cat === c} onClick={() => { setCat(c); setNuevo(false) }}
                  className={`shrink-0 rounded-full border px-4 py-2 text-sm font-semibold ${cat === c ? 'border-brand bg-brand text-white' : 'border-line bg-white hover:bg-mist'}`}>
                  {nombreCat(c)} ({todas.filter((e) => e.categoria === c).length})
                </button>
              ))}
            </div>
            <div className="space-y-3">
              {nuevo && <Entrada e={{ categoria: cat, titulo: '', contenido: '', activo: true, orden: lista.length + 1 }} categorias={categorias} onChanged={() => { setNuevo(false); st.reload() }} onCancel={() => setNuevo(false)} />}
              {lista.map((e, i) => (
                <Entrada key={`${e.id}-${e.titulo}-${e.contenido}-${e.activo}-${e.orden}-${e.categoria}`} e={e} categorias={categorias} onChanged={st.reload}
                  onMover={(d) => mover(lista, i, d)} primero={i === 0} ultimo={i === lista.length - 1} />
              ))}
              {lista.length === 0 && !nuevo && <p className="card p-6 text-center text-muted">No hay entradas en esta categoría.</p>}
              <Btn variant="secondary" onClick={() => setNuevo(true)} disabled={nuevo}><Plus className="h-4 w-4" /> Nueva entrada en “{nombreCat(cat)}”</Btn>
            </div>
          </>
        )
      }}
    </Async>
  )
}

function Simulador() {
  const ui = useUi()
  const st = useLoad(async () => {
    const [servicios, extras, niveles] = await Promise.all([get('/api/admin/services'), get('/api/admin/extras'), get('/api/admin/complexity-levels')])
    return { servicios: servicios.filter((s) => s.precio_unico != null), extras, niveles }
  })
  const [slug, setSlug] = useState('')
  const [sel, setSel] = useState([])
  const [nivel, setNivel] = useState('')
  const [res, setRes] = useState(null)
  const [cargando, setCargando] = useState(false)

  async function calcular(servicio, nv) {
    setCargando(true)
    try { setRes(await post('/api/quote/estimate', { servicio, extras: sel, complejidad: nv })) } catch (e) { setRes(null); ui.err(e) } finally { setCargando(false) }
  }
  return (
    <Async state={st}>
      {({ servicios, extras, niveles }) => {
        const s = servicios.find((x) => x.slug === (slug || servicios[0]?.slug))
        const aplicables = extras.filter((e) => e.service_ids.length === 0 || e.service_ids.includes(s?.id))
        const nv = nivel || niveles[0]?.nombre
        return (
          <div className="grid gap-5 lg:grid-cols-2">
            <div className="card space-y-5 p-5">
              <p className="text-sm text-muted">Usa la misma fórmula que el bot: (base + extras) × complejidad, con rango ±%.</p>
              <Field label="Servicio">
                <Select value={s?.slug || ''} onChange={(e) => { setSlug(e.target.value); setSel([]); setRes(null) }}>
                  {servicios.map((x) => <option key={x.id} value={x.slug}>{x.nombre} (S/{x.precio_unico})</option>)}
                </Select>
              </Field>
              <fieldset>
                <legend className="mb-2 text-sm font-semibold">Extras</legend>
                {aplicables.length === 0 ? <p className="text-sm text-muted">Este servicio no tiene extras.</p> : (
                  <div className="space-y-2">
                    {aplicables.map((e) => (
                      <label key={e.id} className="flex items-center gap-3 text-sm">
                        <input type="checkbox" className="h-5 w-5 accent-[#2563EB]" checked={sel.includes(e.id)} onChange={() => setSel((a) => (a.includes(e.id) ? a.filter((i) => i !== e.id) : [...a, e.id]))} />
                        <span className="flex-1">{e.nombre}</span><span className="font-semibold">+S/{e.precio}</span>
                      </label>
                    ))}
                  </div>
                )}
              </fieldset>
              <Field label="Complejidad">
                <Select value={nv} onChange={(e) => setNivel(e.target.value)}>
                  {niveles.map((n) => <option key={n.id} value={n.nombre}>{n.nombre} (×{n.multiplicador})</option>)}
                </Select>
              </Field>
              <Btn onClick={() => calcular(s.slug, nv)} loading={cargando} className="w-full"><Calculator className="h-4 w-4" /> Calcular rango</Btn>
            </div>
            <div className="card p-5">
              <h2 className="text-lg font-bold">Lo que diría el bot</h2>
              {!res ? <p className="mt-3 text-muted">Elige las opciones y calcula.</p> : (
                <div className="mt-4 space-y-4">
                  <p className="text-4xl font-extrabold text-brand">S/{res.minimo.toLocaleString('en-US')} – S/{res.maximo.toLocaleString('en-US')}</p>
                  <dl className="grid grid-cols-2 gap-3 text-sm">
                    <div><dt className="text-muted">Base</dt><dd className="font-semibold">S/{res.base}</dd></div>
                    <div><dt className="text-muted">Extras</dt><dd className="font-semibold">S/{res.extras_total}</dd></div>
                    <div><dt className="text-muted">Complejidad</dt><dd className="font-semibold">{res.complejidad} (×{res.multiplicador})</dd></div>
                    <div><dt className="text-muted">Estimado central</dt><dd className="font-semibold">S/{res.estimado}</dd></div>
                    <div><dt className="text-muted">Rango</dt><dd className="font-semibold">±{res.porcentaje}%</dd></div>
                    {res.precio_mensual != null && <div><dt className="text-muted">Mensual</dt><dd className="font-semibold">S/{res.precio_mensual}</dd></div>}
                  </dl>
                  {res.nota_precio && <p className="text-sm text-muted">{res.nota_precio}</p>}
                  {res.lanzamiento && <p className="rounded-xl bg-emerald-50 p-3 text-sm font-medium text-emerald-800">Precio de lanzamiento (−{res.lanzamiento.descuento}%): S/{res.lanzamiento.minimo} – S/{res.lanzamiento.maximo}</p>}
                  <p className="text-sm italic text-muted">{res.aviso}</p>
                </div>
              )}
            </div>
          </div>
        )
      }}
    </Async>
  )
}

export default function BotAdmin() {
  const [tab, setTab] = useState('conocimiento')
  return (
    <>
      <PageHeader title="Bot" subtitle="Lo que sabe y cómo se comporta tu asistente" />
      <div className="mb-5 inline-flex rounded-full border border-line bg-white p-1" role="tablist">
        {[['conocimiento', 'Conocimiento y reglas'], ['simulador', 'Simulador de cotización']].map(([id, l]) => (
          <button key={id} type="button" role="tab" aria-selected={tab === id} onClick={() => setTab(id)}
            className={`rounded-full px-4 py-2 text-sm font-semibold ${tab === id ? 'bg-brand text-white' : 'text-navy/70'}`}>{l}</button>
        ))}
      </div>
      {tab === 'conocimiento' ? <Conocimiento /> : <Simulador />}
    </>
  )
}
