import { useState } from 'react'
import { Plus, Trash2 } from 'lucide-react'
import { del, get, patch, post } from '../api.js'
import { Async, Btn, Field, Input, PageHeader, Textarea, useLoad, useUi } from '../ui.jsx'

function ExtraRow({ e, servicios, onChanged, onCancel }) {
  const ui = useUi()
  const nuevo = !e.id
  const [f, setF] = useState({ nombre: e.nombre, precio: e.precio, service_ids: e.service_ids })
  const [g, setG] = useState(false)
  const todos = f.service_ids.length === 0
  const toggle = (id) => setF((x) => ({ ...x, service_ids: x.service_ids.includes(id) ? x.service_ids.filter((i) => i !== id) : [...x.service_ids, id] }))
  const sucio = nuevo || f.nombre !== e.nombre || Number(f.precio) !== e.precio || JSON.stringify([...f.service_ids].sort()) !== JSON.stringify([...e.service_ids].sort())

  async function guardar() {
    setG(true)
    const body = { nombre: f.nombre.trim(), precio: Math.max(0, parseInt(f.precio, 10) || 0), service_ids: f.service_ids }
    try {
      if (nuevo) await post('/api/admin/extras', body); else await patch(`/api/admin/extras/${e.id}`, body)
      ui.ok('Extra guardado'); onChanged()
    } catch (err) { ui.err(err) } finally { setG(false) }
  }
  async function borrar() {
    if (!(await ui.confirm(`Se eliminará el extra "${e.nombre}".`))) return
    try { await del(`/api/admin/extras/${e.id}`); ui.ok('Extra eliminado'); onChanged() } catch (err) { ui.err(err) }
  }
  return (
    <div className="card space-y-4 p-4 sm:p-5">
      <div className="grid gap-4 sm:grid-cols-[1fr_160px]">
        <Field label="Nombre"><Input value={f.nombre} onChange={(ev) => setF({ ...f, nombre: ev.target.value })} maxLength={150} /></Field>
        <Field label="Precio (S/)"><Input type="number" min="0" inputMode="numeric" value={f.precio} onChange={(ev) => setF({ ...f, precio: ev.target.value })} /></Field>
      </div>
      <fieldset>
        <legend className="mb-2 text-sm font-semibold">Aplica a</legend>
        <label className="mb-2 flex items-center gap-2 text-sm">
          <input type="checkbox" checked={todos} onChange={() => setF({ ...f, service_ids: todos ? servicios.map((s) => s.id) : [] })} className="h-5 w-5 accent-[#2563EB]" />
          Todos los servicios
        </label>
        {!todos && (
          <div className="flex flex-wrap gap-2">
            {servicios.map((s) => (
              <label key={s.id} className={`cursor-pointer rounded-full border px-3 py-1.5 text-sm font-medium ${f.service_ids.includes(s.id) ? 'border-brand bg-blue-50 text-brand' : 'border-line'}`}>
                <input type="checkbox" className="sr-only" checked={f.service_ids.includes(s.id)} onChange={() => toggle(s.id)} />
                {s.nombre}
              </label>
            ))}
          </div>
        )}
      </fieldset>
      <div className="flex flex-wrap justify-between gap-2">
        {nuevo ? <Btn variant="ghost" onClick={onCancel}>Cancelar</Btn> : <Btn variant="danger" onClick={borrar}><Trash2 className="h-4 w-4" /> Eliminar</Btn>}
        <Btn onClick={guardar} loading={g} disabled={!sucio || !f.nombre.trim()}>Guardar</Btn>
      </div>
    </div>
  )
}

function NivelRow({ n, onChanged, onCancel }) {
  const ui = useUi()
  const nuevo = !n.id
  const [f, setF] = useState({ nombre: n.nombre, multiplicador: n.multiplicador, descripcion: n.descripcion })
  const [g, setG] = useState(false)
  const sucio = nuevo || f.nombre !== n.nombre || Number(f.multiplicador) !== n.multiplicador || f.descripcion !== n.descripcion
  async function guardar() {
    const mult = parseFloat(String(f.multiplicador).replace(',', '.'))
    if (!(mult > 0 && mult <= 10)) return ui.err(new Error('El multiplicador debe ser mayor que 0 y hasta 10.'))
    setG(true)
    const body = { nombre: f.nombre.trim(), multiplicador: mult, descripcion: f.descripcion }
    try {
      if (nuevo) await post('/api/admin/complexity-levels', body); else await patch(`/api/admin/complexity-levels/${n.id}`, body)
      ui.ok('Nivel guardado'); onChanged()
    } catch (err) { ui.err(err) } finally { setG(false) }
  }
  async function borrar() {
    if (!(await ui.confirm(`Se eliminará el nivel "${n.nombre}".`))) return
    try { await del(`/api/admin/complexity-levels/${n.id}`); ui.ok('Nivel eliminado'); onChanged() } catch (err) { ui.err(err) }
  }
  return (
    <div className="card space-y-4 p-4 sm:p-5">
      <div className="grid gap-4 sm:grid-cols-[1fr_160px]">
        <Field label="Nombre"><Input value={f.nombre} onChange={(e) => setF({ ...f, nombre: e.target.value })} maxLength={50} /></Field>
        <Field label="Multiplicador" hint="Ej. 1, 1.35, 1.7"><Input inputMode="decimal" value={f.multiplicador} onChange={(e) => setF({ ...f, multiplicador: e.target.value })} /></Field>
      </div>
      <Field label="Descripción (la usa el bot)"><Textarea value={f.descripcion} onChange={(e) => setF({ ...f, descripcion: e.target.value })} /></Field>
      <div className="flex flex-wrap justify-between gap-2">
        {nuevo ? <Btn variant="ghost" onClick={onCancel}>Cancelar</Btn> : <Btn variant="danger" onClick={borrar}><Trash2 className="h-4 w-4" /> Eliminar</Btn>}
        <Btn onClick={guardar} loading={g} disabled={!sucio || !f.nombre.trim()}>Guardar</Btn>
      </div>
    </div>
  )
}

export default function ExtrasComplexity() {
  const [nuevoExtra, setNuevoExtra] = useState(false)
  const [nuevoNivel, setNuevoNivel] = useState(false)
  const st = useLoad(async () => {
    const [extras, niveles, servicios] = await Promise.all([get('/api/admin/extras'), get('/api/admin/complexity-levels'), get('/api/admin/services')])
    return { extras, niveles, servicios }
  })
  return (
    <>
      <PageHeader title="Extras y complejidad" subtitle="Alimentan la cotización de la web y del bot" />
      <Async state={st}>
        {({ extras, niveles, servicios }) => (
          <div className="space-y-10">
            <section>
              <div className="mb-3 flex items-center justify-between"><h2 className="text-xl font-bold">Extras</h2>
                <Btn variant="secondary" onClick={() => setNuevoExtra(true)} disabled={nuevoExtra}><Plus className="h-4 w-4" /> Nuevo extra</Btn></div>
              <div className="space-y-3">
                {nuevoExtra && <ExtraRow e={{ nombre: '', precio: 0, service_ids: [] }} servicios={servicios} onChanged={() => { setNuevoExtra(false); st.reload() }} onCancel={() => setNuevoExtra(false)} />}
                {extras.map((e) => <ExtraRow key={`${e.id}-${e.nombre}-${e.precio}-${e.service_ids}`} e={e} servicios={servicios} onChanged={st.reload} />)}
              </div>
            </section>
            <section>
              <div className="mb-3 flex items-center justify-between"><h2 className="text-xl font-bold">Niveles de complejidad</h2>
                <Btn variant="secondary" onClick={() => setNuevoNivel(true)} disabled={nuevoNivel}><Plus className="h-4 w-4" /> Nuevo nivel</Btn></div>
              <div className="space-y-3">
                {nuevoNivel && <NivelRow n={{ nombre: '', multiplicador: 1, descripcion: '' }} onChanged={() => { setNuevoNivel(false); st.reload() }} onCancel={() => setNuevoNivel(false)} />}
                {niveles.map((n) => <NivelRow key={`${n.id}-${n.nombre}-${n.multiplicador}`} n={n} onChanged={st.reload} />)}
              </div>
            </section>
          </div>
        )}
      </Async>
    </>
  )
}
