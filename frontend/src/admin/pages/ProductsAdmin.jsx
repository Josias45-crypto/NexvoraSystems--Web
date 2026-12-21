import { useState } from 'react'
import { ArrowDown, ArrowUp, ChevronDown, Plus, Trash2 } from 'lucide-react'
import { del, get, patch, post } from '../api.js'
import { Async, Badge, Btn, Field, Input, PageHeader, Textarea, Toggle, slugify, useLoad, useUi } from '../ui.jsx'

const NUM = (v) => (v === '' || v === null || v === undefined ? null : Math.max(0, parseInt(v, 10) || 0))

function Editor({ p, onChanged, onMover, primero, ultimo }) {
  const ui = useUi()
  const nuevo = !p.id
  const [abierto, setAbierto] = useState(nuevo)
  const [f, setF] = useState({ ...p, precio_desde: p.precio_desde ?? '', mantenimiento_mensual: p.mantenimiento_mensual ?? '' })
  const [slugManual, setSlugManual] = useState(!nuevo)
  const [guardando, setGuardando] = useState(false)
  const set = (k, v) => setF((x) => ({ ...x, [k]: v }))

  async function guardar() {
    setGuardando(true)
    const body = {
      nombre: f.nombre.trim(), slug: f.slug.trim(), problema: f.problema, beneficios: f.beneficios, incluye: f.incluye,
      no_incluye: f.no_incluye, nota: f.nota, precio_desde: NUM(f.precio_desde) ?? 0,
      mantenimiento_mensual: NUM(f.mantenimiento_mensual), activo: f.activo, orden: Number(f.orden) || 0,
    }
    try {
      if (nuevo) await post('/api/admin/products', body)
      else await patch(`/api/admin/products/${p.id}`, body)
      ui.ok('Producto guardado')
      onChanged()
    } catch (e) { ui.err(e) } finally { setGuardando(false) }
  }
  async function borrar() {
    if (!(await ui.confirm(`Se eliminará "${p.nombre}". Si solo quieres ocultarlo, desactívalo en su lugar.`))) return
    try { await del(`/api/admin/products/${p.id}`); ui.ok('Producto eliminado'); onChanged() } catch (e) { ui.err(e) }
  }

  return (
    <div className="card overflow-hidden">
      <div className="flex items-center gap-2 p-3 sm:p-4">
        <button type="button" onClick={() => setAbierto((v) => !v)} aria-expanded={abierto} className="flex min-w-0 flex-1 items-center gap-3 text-left">
          <ChevronDown className={`h-5 w-5 shrink-0 transition ${abierto ? 'rotate-180' : ''}`} />
          <span className="min-w-0">
            <span className="block truncate font-bold">{nuevo ? 'Nuevo producto' : p.nombre}</span>
            {!nuevo && <span className="text-sm text-muted">desde S/{p.precio_desde}</span>}
          </span>
          {!nuevo && !p.activo && <Badge tone="gray">Oculto</Badge>}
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
            <Field label="Identificador (slug)" hint="Solo minúsculas, números y guiones."><Input value={f.slug} onChange={(e) => { setSlugManual(true); set('slug', e.target.value) }} maxLength={150} /></Field>
          </div>
          <Field label="Problema que resuelve" hint="Una frase, en lenguaje de cliente."><Input value={f.problema} onChange={(e) => set('problema', e.target.value)} maxLength={400} /></Field>
          <Field label="3 beneficios" hint="Uno por línea."><Textarea rows={3} value={f.beneficios} onChange={(e) => set('beneficios', e.target.value)} /></Field>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Incluye" hint="Uno por línea."><Textarea rows={5} value={f.incluye} onChange={(e) => set('incluye', e.target.value)} /></Field>
            <Field label="No incluye" hint="Uno por línea."><Textarea rows={5} value={f.no_incluye} onChange={(e) => set('no_incluye', e.target.value)} /></Field>
          </div>
          <Field label="Nota (opcional)"><Input value={f.nota} onChange={(e) => set('nota', e.target.value)} maxLength={500} /></Field>
          <div className="grid gap-4 sm:grid-cols-3">
            <Field label="Precio desde (S/)"><Input type="number" min="0" inputMode="numeric" value={f.precio_desde} onChange={(e) => set('precio_desde', e.target.value)} /></Field>
            <Field label="Mantenimiento mensual (S/)" hint="Vacío = no se muestra."><Input type="number" min="0" inputMode="numeric" value={f.mantenimiento_mensual} onChange={(e) => set('mantenimiento_mensual', e.target.value)} /></Field>
            <Field label="Orden" hint="Menor número aparece primero."><Input type="number" min="0" value={f.orden} onChange={(e) => set('orden', e.target.value)} /></Field>
          </div>
          <Toggle label="Visible en la web (y para el bot)" checked={f.activo} onChange={(v) => set('activo', v)} />
          <div className="flex flex-wrap justify-between gap-2 border-t border-line pt-4">
            {!nuevo ? <Btn variant="danger" onClick={borrar}><Trash2 className="h-4 w-4" /> Eliminar</Btn> : <span />}
            <Btn onClick={guardar} loading={guardando}>Guardar producto</Btn>
          </div>
        </div>
      )}
    </div>
  )
}

export default function ProductsAdmin() {
  const ui = useUi()
  const [creando, setCreando] = useState(false)
  const st = useLoad(() => get('/api/admin/products'))
  async function mover(lista, i, d) {
    const n = [...lista]
    ;[n[i], n[i + d]] = [n[i + d], n[i]]
    try {
      await Promise.all(n.map((x, k) => (x.orden !== k + 1 ? patch(`/api/admin/products/${x.id}`, { orden: k + 1 }) : null)))
      st.reload()
    } catch (e) { ui.err(e) }
  }
  return (
    <>
      <PageHeader title="Productos" subtitle="Catálogo con precios “desde”. Los cambios se ven en el bot al instante; para la web, reconstruye el sitio en Ajustes.">
        <Btn onClick={() => setCreando(true)} disabled={creando}><Plus className="h-4 w-4" /> Nuevo producto</Btn>
      </PageHeader>
      <Async state={st}>
        {(productos) => (
          <div className="space-y-3">
            {creando && (
              <Editor
                p={{ nombre: '', slug: '', problema: '', beneficios: '', incluye: '', no_incluye: '', nota: '', precio_desde: '', mantenimiento_mensual: null, activo: true, orden: productos.length + 1 }}
                onChanged={() => { setCreando(false); st.reload() }}
              />
            )}
            {productos.map((p, i) => (
              <Editor key={`${p.id}-${p.nombre}-${p.orden}`} p={p} onChanged={st.reload} onMover={(d) => mover(productos, i, d)} primero={i === 0} ultimo={i === productos.length - 1} />
            ))}
          </div>
        )}
      </Async>
    </>
  )
}
