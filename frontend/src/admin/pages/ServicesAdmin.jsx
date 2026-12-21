import { useState } from 'react'
import { ArrowDown, ArrowUp, ChevronDown, Plus, Trash2, Upload } from 'lucide-react'
import { api, del, get, patch, post } from '../api.js'
import { Async, Badge, Btn, Field, Input, PageHeader, Textarea, Toggle, slugify, useLoad, useUi } from '../ui.jsx'

const NUM = (v) => (v === '' || v === null || v === undefined ? null : Math.max(0, parseInt(v, 10) || 0))

function Imagenes({ slug, media, onChanged }) {
  const ui = useUi()
  const [subiendo, setSubiendo] = useState(false)
  const imgs = media.filter((m) => m.uso === `servicio_${slug}`)
  async function subir(e) {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    setSubiendo(true)
    try {
      const form = new FormData()
      form.append('archivo', file)
      form.append('uso', `servicio_${slug}`)
      await api('/api/admin/media/upload', { method: 'POST', form })
      ui.ok('Imagen subida')
      onChanged()
    } catch (err) { ui.err(err) } finally { setSubiendo(false) }
  }
  async function borrar(m) {
    if (!(await ui.confirm('Se eliminará la imagen del servicio.'))) return
    try { await del(`/api/admin/media/${m.id}`); ui.ok('Imagen eliminada'); onChanged() } catch (err) { ui.err(err) }
  }
  return (
    <div>
      <p className="mb-2 text-sm font-semibold">Imágenes del servicio</p>
      <div className="flex flex-wrap gap-3">
        {imgs.map((m) => (
          <div key={m.id} className="relative">
            <img src={m.url} alt="" className="h-24 w-36 rounded-xl border border-line object-cover" />
            <button type="button" aria-label="Eliminar imagen" onClick={() => borrar(m)} className="absolute right-1 top-1 rounded-lg bg-white/90 p-1.5 text-red-600 shadow">
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
        <label className="flex h-24 w-36 cursor-pointer flex-col items-center justify-center gap-1 rounded-xl border-2 border-dashed border-line text-sm font-semibold text-muted hover:border-brand hover:text-brand">
          <Upload className="h-5 w-5" /> {subiendo ? 'Subiendo…' : 'Subir'}
          <input type="file" accept="image/png,image/jpeg,image/webp,image/gif" className="sr-only" onChange={subir} disabled={subiendo} />
        </label>
      </div>
    </div>
  )
}

function Editor({ s, media, onChanged, onMover, primero, ultimo }) {
  const ui = useUi()
  const nuevo = !s.id
  const [abierto, setAbierto] = useState(nuevo)
  const [f, setF] = useState({ ...s, precio_unico: s.precio_unico ?? '', precio_mensual: s.precio_mensual ?? '' })
  const [slugManual, setSlugManual] = useState(!nuevo)
  const [guardando, setGuardando] = useState(false)
  const set = (k, v) => setF((x) => ({ ...x, [k]: v }))

  async function guardar() {
    setGuardando(true)
    const body = {
      nombre: f.nombre.trim(), slug: f.slug.trim(), descripcion: f.descripcion, incluye_basico: f.incluye_basico,
      precio_unico: NUM(f.precio_unico), precio_mensual: NUM(f.precio_mensual), nota_precio: f.nota_precio,
      plazo: f.plazo, activo: f.activo, orden: Number(f.orden) || 0,
    }
    try {
      if (nuevo) await post('/api/admin/services', body)
      else await patch(`/api/admin/services/${s.id}`, body)
      ui.ok('Servicio guardado')
      onChanged()
    } catch (e) { ui.err(e) } finally { setGuardando(false) }
  }
  async function borrar() {
    if (!(await ui.confirm(`Se eliminará "${s.nombre}". Si solo quieres ocultarlo, desactívalo en su lugar.`))) return
    try { await del(`/api/admin/services/${s.id}`); ui.ok('Servicio eliminado'); onChanged() } catch (e) { ui.err(e) }
  }

  return (
    <div className="card overflow-hidden">
      <div className="flex items-center gap-2 p-3 sm:p-4">
        <button type="button" onClick={() => setAbierto((v) => !v)} aria-expanded={abierto} className="flex min-w-0 flex-1 items-center gap-3 text-left">
          <ChevronDown className={`h-5 w-5 shrink-0 transition ${abierto ? 'rotate-180' : ''}`} />
          <span className="min-w-0">
            <span className="block truncate font-bold">{nuevo ? 'Nuevo servicio' : s.nombre}</span>
            {!nuevo && <span className="text-sm text-muted">{s.precio_unico != null ? `S/${s.precio_unico}` : 'Sin precio'}</span>}
          </span>
          {!nuevo && !s.activo && <Badge tone="gray">Oculto</Badge>}
        </button>
        {!nuevo && (
          <div className="flex">
            <button type="button" aria-label="Subir" disabled={primero} onClick={() => onMover(-1)} className="rounded-lg p-2 hover:bg-mist disabled:opacity-30"><ArrowUp className="h-4 w-4" /></button>
            <button type="button" aria-label="Bajar" disabled={ultimo} onClick={() => onMover(1)} className="rounded-lg p-2 hover:bg-mist disabled:opacity-30"><ArrowDown className="h-4 w-4" /></button>
          </div>
        )}
      </div>
      {abierto && (
        <div className="space-y-4 border-t border-line p-4 sm:p-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Nombre"><Input value={f.nombre} onChange={(e) => { set('nombre', e.target.value); if (!slugManual) set('slug', slugify(e.target.value)) }} maxLength={150} /></Field>
            <Field label="Dirección web (slug)" hint="Solo minúsculas, números y guiones."><Input value={f.slug} onChange={(e) => { setSlugManual(true); set('slug', e.target.value) }} maxLength={150} /></Field>
          </div>
          <Field label="Descripción corta"><Textarea value={f.descripcion} onChange={(e) => set('descripcion', e.target.value)} /></Field>
          <Field label="Qué incluye la versión básica" hint="Sepáralo con comas o con saltos de línea; cada elemento sale como un punto."><Textarea rows={3} value={f.incluye_basico} onChange={(e) => set('incluye_basico', e.target.value)} /></Field>
          <div className="grid gap-4 sm:grid-cols-3">
            <Field label="Precio desde (S/)"><Input type="number" min="0" inputMode="numeric" value={f.precio_unico} onChange={(e) => set('precio_unico', e.target.value)} /></Field>
            <Field label="Precio mensual (S/)" hint="Vacío si no aplica."><Input type="number" min="0" inputMode="numeric" value={f.precio_mensual} onChange={(e) => set('precio_mensual', e.target.value)} /></Field>
            <Field label="Plazo referencial"><Input value={f.plazo} onChange={(e) => set('plazo', e.target.value)} placeholder="2–3 semanas" maxLength={100} /></Field>
          </div>
          <Field label="Nota de precio"><Input value={f.nota_precio} onChange={(e) => set('nota_precio', e.target.value)} maxLength={500} /></Field>
          <div className="grid gap-4 sm:grid-cols-2 sm:items-end">
            <Field label="Orden" hint="Menor número aparece primero."><Input type="number" min="0" value={f.orden} onChange={(e) => set('orden', e.target.value)} /></Field>
            <Toggle label="Visible en la web" checked={f.activo} onChange={(v) => set('activo', v)} />
          </div>
          {!nuevo && <Imagenes slug={s.slug} media={media} onChanged={onChanged} />}
          {nuevo && <p className="text-sm text-muted">Guarda el servicio para poder subir imágenes.</p>}
          <div className="flex flex-wrap justify-between gap-2 border-t border-line pt-4">
            {!nuevo ? <Btn variant="danger" onClick={borrar}><Trash2 className="h-4 w-4" /> Eliminar</Btn> : <span />}
            <Btn onClick={guardar} loading={guardando}>Guardar servicio</Btn>
          </div>
        </div>
      )}
    </div>
  )
}

export default function ServicesAdmin() {
  const ui = useUi()
  const [creando, setCreando] = useState(false)
  const st = useLoad(async () => {
    const [servicios, media] = await Promise.all([get('/api/admin/services'), get('/api/admin/media')])
    return { servicios, media }
  })
  async function mover(lista, i, d) {
    const j = i + d
    const n = [...lista]
    ;[n[i], n[j]] = [n[j], n[i]]
    try {
      await Promise.all(n.map((s, k) => (s.orden !== k + 1 ? patch(`/api/admin/services/${s.id}`, { orden: k + 1 }) : null)))
      st.reload()
    } catch (e) { ui.err(e) }
  }
  return (
    <>
      <PageHeader title="Servicios" subtitle="Precios, descripciones, plazos e imágenes">
        <Btn onClick={() => setCreando(true)} disabled={creando}><Plus className="h-4 w-4" /> Nuevo servicio</Btn>
      </PageHeader>
      <Async state={st}>
        {({ servicios, media }) => (
          <div className="space-y-3">
            {creando && (
              <Editor
                s={{ nombre: '', slug: '', descripcion: '', incluye_basico: '', precio_unico: null, precio_mensual: null, nota_precio: '', plazo: '', activo: true, orden: servicios.length + 1 }}
                media={media}
                onChanged={() => { setCreando(false); st.reload() }}
              />
            )}
            {servicios.map((s, i) => (
              <Editor key={`${s.id}-${s.nombre}-${s.orden}`} s={s} media={media} onChanged={st.reload} onMover={(d) => mover(servicios, i, d)} primero={i === 0} ultimo={i === servicios.length - 1} />
            ))}
          </div>
        )}
      </Async>
    </>
  )
}
