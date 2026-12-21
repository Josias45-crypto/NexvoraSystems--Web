import { Link } from 'react-router-dom'
import { CalendarCheck, FileText, Image as ImageIcon, Newspaper, Package, Bot, Clock, Settings } from 'lucide-react'
import { get } from '../api.js'
import { Async, Badge, PageHeader, fechaHora, useLoad } from '../ui.jsx'

const ACCESOS = [
  ['/admin/citas', 'Citas', CalendarCheck],
  ['/admin/novedades', 'Nueva novedad', Newspaper],
  ['/admin/textos', 'Textos de la web', FileText],
  ['/admin/servicios', 'Servicios y precios', Package],
  ['/admin/bot', 'Bot y simulador', Bot],
  ['/admin/imagenes', 'Imágenes', ImageIcon],
  ['/admin/ajustes', 'Ajustes', Settings],
]

export default function Dashboard() {
  const st = useLoad(async () => {
    const [citas, posts] = await Promise.all([get('/api/admin/appointments'), get('/api/admin/posts')])
    return { citas, posts }
  })
  return (
    <>
      <PageHeader title="Inicio" subtitle="Resumen de tu negocio" />
      <Async state={st}>
        {({ citas, posts }) => {
          const ahora = new Date()
          const pendientes = citas.filter((c) => ['pendiente', 'pendiente_agendar'].includes(c.estado))
          const proximas = citas
            .filter((c) => ['pendiente', 'confirmada'].includes(c.estado) && c.fecha_hora && new Date(c.fecha_hora) >= ahora)
            .sort((a, b) => new Date(a.fecha_hora) - new Date(b.fecha_hora))
            .slice(0, 5)
          const publicados = posts.filter((p) => p.publicado).length
          return (
            <div className="space-y-6">
              <div className="grid gap-4 sm:grid-cols-3">
                <Link to="/admin/citas" className="card card-hover p-5">
                  <p className="text-sm text-muted">Citas nuevas (pendientes)</p>
                  <p className="mt-1 text-4xl font-extrabold text-brand">{pendientes.length}</p>
                </Link>
                <Link to="/admin/citas" className="card card-hover p-5">
                  <p className="text-sm text-muted">Próximas citas</p>
                  <p className="mt-1 text-4xl font-extrabold">{proximas.length}</p>
                </Link>
                <Link to="/admin/novedades" className="card card-hover p-5">
                  <p className="text-sm text-muted">Novedades publicadas</p>
                  <p className="mt-1 text-4xl font-extrabold">
                    {publicados}
                    <span className="text-base font-semibold text-muted"> de {posts.length}</span>
                  </p>
                </Link>
              </div>

              <section className="card p-5">
                <h2 className="text-lg font-bold">Próximas citas</h2>
                {proximas.length === 0 ? (
                  <p className="mt-3 text-muted">No tienes citas próximas.</p>
                ) : (
                  <ul className="mt-3 divide-y divide-line">
                    {proximas.map((c) => (
                      <li key={c.id} className="flex items-center justify-between gap-3 py-3">
                        <div className="min-w-0">
                          <p className="truncate font-semibold">{c.nombre}{c.negocio && <span className="font-normal text-muted"> · {c.negocio}</span>}</p>
                          <p className="flex items-center gap-1.5 text-sm text-muted"><Clock className="h-3.5 w-3.5" /> {fechaHora(c.fecha_hora)}</p>
                        </div>
                        <Badge tone={c.estado === 'pendiente' ? 'amber' : 'green'}>{c.estado}</Badge>
                      </li>
                    ))}
                  </ul>
                )}
              </section>

              <section>
                <h2 className="mb-3 text-lg font-bold">Accesos rápidos</h2>
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
                  {ACCESOS.map(([to, label, Icon]) => (
                    <Link key={to + label} to={to} className="card card-hover flex flex-col items-start gap-3 p-4">
                      <Icon className="h-6 w-6 text-brand" aria-hidden="true" />
                      <span className="text-sm font-semibold">{label}</span>
                    </Link>
                  ))}
                </div>
              </section>
            </div>
          )
        }}
      </Async>
    </>
  )
}
