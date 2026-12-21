import { useState } from 'react'
import { Mail, MessageCircle, Phone, Trash2 } from 'lucide-react'
import { del, get, patch } from '../api.js'
import { Async, Badge, Btn, Field, Input, Modal, PageHeader, Select, fechaHora, useLoad, useUi } from '../ui.jsx'

const ESTADOS = ['pendiente_agendar', 'pendiente', 'confirmada', 'completada', 'cancelada']
const TONO = { pendiente_agendar: 'amber', pendiente: 'amber', confirmada: 'blue', completada: 'green', cancelada: 'red' }

export function waCliente(celular, mensaje) {
  let n = String(celular).replace(/\D/g, '')
  if (n.length === 9) n = '51' + n
  return `https://wa.me/${n}${mensaje ? `?text=${encodeURIComponent(mensaje)}` : ''}`
}

function Detalle({ cita, servicios, onClose, onChanged }) {
  const ui = useUi()
  const [estado, setEstado] = useState(cita.estado)
  const [guardando, setGuardando] = useState(false)
  // datetime-local trabaja en hora local sin zona; la API guarda hora de Perú.
  const fechaInicial = cita.fecha_hora ? cita.fecha_hora.slice(0, 16) : ''
  const [fecha, setFecha] = useState(fechaInicial)
  const servicio = servicios.find((s) => s.id === cita.servicio_id)

  async function guardar() {
    setGuardando(true)
    try {
      const cambios = {}
      if (estado !== cita.estado) cambios.estado = estado
      if (fecha && fecha !== fechaInicial) cambios.fecha_hora = `${fecha}:00`
      await patch(`/api/admin/appointments/${cita.id}`, cambios)
      ui.ok(cambios.fecha_hora ? 'Cita guardada y aviso enviado a Telegram' : 'Cita actualizada')
      onChanged()
      onClose()
    } catch (e) {
      ui.err(e)
    } finally {
      setGuardando(false)
    }
  }
  async function borrar() {
    if (!(await ui.confirm('Se eliminará esta cita de forma permanente.'))) return
    try {
      await del(`/api/admin/appointments/${cita.id}`)
      ui.ok('Cita eliminada')
      onChanged()
      onClose()
    } catch (e) {
      ui.err(e)
    }
  }
  const fila = (k, v) => v ? (<div><dt className="text-xs font-semibold uppercase tracking-wide text-muted">{k}</dt><dd className="mt-0.5 whitespace-pre-wrap break-words">{v}</dd></div>) : null

  return (
    <Modal title={`Cita de ${cita.nombre}`} onClose={onClose} wide>
      <dl className="grid gap-4 sm:grid-cols-2">
        {fila('Fecha y hora', fechaHora(cita.fecha_hora) || 'Pendiente de agendar')}
        {fila('Negocio', cita.negocio)}
        {fila('Celular', cita.celular)}
        {fila('Correo', cita.correo)}
        {fila('Servicio', servicio?.nombre)}
        {fila('Rango estimado', cita.rango_estimado)}
        <div className="sm:col-span-2">{fila('Necesidad', cita.necesidad)}</div>
        <div className="sm:col-span-2">{fila('Resumen del chat', cita.resumen_chat)}</div>
      </dl>
      <div className="mt-6 grid gap-4 border-t border-line pt-5 sm:grid-cols-2 sm:items-end">
        <Field label="Fecha y hora (reprogramar)" hint="Hora de Perú. Al cambiarla se avisa por Telegram.">
          <Input type="datetime-local" value={fecha} onChange={(e) => setFecha(e.target.value)} />
        </Field>
        <Field label="Estado">
          <Select value={estado} onChange={(e) => setEstado(e.target.value)}>
            {ESTADOS.map((e) => <option key={e} value={e}>{e.replace('_', ' ')}</option>)}
          </Select>
        </Field>
        <Btn className="sm:col-span-2 sm:justify-self-start" onClick={guardar} loading={guardando} disabled={estado === cita.estado && (!fecha || fecha === fechaInicial)}>Guardar cambios</Btn>
      </div>
      <div className="mt-4 flex flex-wrap gap-2">
        <a className="btn btn-primary min-h-11 bg-[#1fae53] px-4 py-2.5 hover:bg-[#1a9a49]" target="_blank" rel="noopener noreferrer"
          href={waCliente(cita.celular, `Hola ${cita.nombre}, te escribimos de Nexvora Systems sobre tu diagnóstico gratis.`)}>
          <MessageCircle className="h-4 w-4" /> Abrir WhatsApp
        </a>
        <a className="btn btn-secondary min-h-11 px-4 py-2.5" href={`tel:${cita.celular}`}><Phone className="h-4 w-4" /> Llamar</a>
        {cita.correo && <a className="btn btn-secondary min-h-11 px-4 py-2.5" href={`mailto:${cita.correo}`}><Mail className="h-4 w-4" /> Correo</a>}
        <Btn variant="danger" onClick={borrar} className="sm:ml-auto"><Trash2 className="h-4 w-4" /> Eliminar</Btn>
      </div>
    </Modal>
  )
}

export default function Appointments() {
  const [filtro, setFiltro] = useState('todas')
  const [sel, setSel] = useState(null)
  const st = useLoad(async () => {
    const [citas, servicios] = await Promise.all([get('/api/admin/appointments'), get('/api/admin/services')])
    return { citas, servicios }
  })
  return (
    <>
      <PageHeader title="Citas" subtitle="Reuniones de diagnóstico agendadas" />
      <Async state={st}>
        {({ citas, servicios }) => {
          const lista = filtro === 'todas' ? citas : citas.filter((c) => c.estado === filtro)
          return (
            <>
              <div className="mb-4 flex flex-wrap gap-2" role="tablist" aria-label="Filtrar por estado">
                {['todas', ...ESTADOS].map((e) => {
                  const n = e === 'todas' ? citas.length : citas.filter((c) => c.estado === e).length
                  return (
                    <button key={e} type="button" role="tab" aria-selected={filtro === e} onClick={() => setFiltro(e)}
                      className={`rounded-full border px-4 py-2 text-sm font-semibold capitalize transition ${filtro === e ? 'border-brand bg-brand text-white' : 'border-line bg-white hover:bg-mist'}`}>
                      {e.replace('_', ' ')} ({n})
                    </button>
                  )
                })}
              </div>
              {lista.length === 0 ? (
                <div className="card p-8 text-center text-muted">No hay citas {filtro !== 'todas' && `con estado "${filtro.replace('_', ' ')}"`}.</div>
              ) : (
                <ul className="space-y-3">
                  {lista.map((c) => (
                    <li key={c.id}>
                      <button type="button" onClick={() => setSel(c)} className="card card-hover flex w-full items-center justify-between gap-3 p-4 text-left">
                        <div className="min-w-0">
                          <p className="truncate font-bold">{c.nombre}{c.negocio && <span className="font-normal text-muted"> · {c.negocio}</span>}</p>
                          <p className="text-sm text-muted">{fechaHora(c.fecha_hora) || 'Sin horario (pendiente de agendar)'} · {c.celular}</p>
                          {c.rango_estimado && <p className="text-sm text-muted">Rango: {c.rango_estimado}</p>}
                        </div>
                        <Badge tone={TONO[c.estado]}>{c.estado.replace('_', ' ')}</Badge>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              {sel && <Detalle cita={sel} servicios={servicios} onClose={() => setSel(null)} onChanged={st.reload} />}
            </>
          )
        }}
      </Async>
    </>
  )
}
