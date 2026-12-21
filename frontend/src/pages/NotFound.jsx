import { Link } from 'react-router-dom'
import { ArrowLeft, Compass } from 'lucide-react'
import Seo from '../components/Seo.jsx'

export default function NotFound() {
  return (
    <>
      <Seo title="Página no encontrada" description="La página que buscas no existe o fue movida." noindex />
      <section className="container-nx flex flex-col items-center py-24 text-center sm:py-32">
        <span className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-brand/10 to-cyan/15 text-brand">
          <Compass className="h-8 w-8" aria-hidden="true" />
        </span>
        <p className="mt-6 text-sm font-semibold uppercase tracking-wider text-brand">Error 404</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-navy sm:text-4xl">No encontramos esta página</h1>
        <p className="mt-4 max-w-md text-lg text-muted">Puede que el enlace esté mal escrito o que la página ya no exista.</p>
        <div className="mt-8 flex flex-col gap-3 sm:flex-row">
          <Link to="/" className="btn btn-primary">
            <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Volver al inicio
          </Link>
          <Link to="/servicios" className="btn btn-secondary">
            Ver servicios
          </Link>
        </div>
      </section>
    </>
  )
}
