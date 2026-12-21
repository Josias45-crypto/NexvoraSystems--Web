import { Link } from 'react-router-dom'
import { Mail, MapPin, Phone, Clock } from 'lucide-react'
import Logo from './Logo.jsx'
import { NAV } from './Header.jsx'
import { useSite } from '../lib/site.jsx'

export default function Footer() {
  const { site, t, marca, wa } = useSite()
  const c = site.contacto || {}
  const h = site.horario || {}
  const servicios = (site.servicios || []).filter((s) => s.slug !== 'boticasalud')

  return (
    <footer className="bg-navy text-white/75">
      <div className="container-nx grid gap-10 py-14 sm:grid-cols-2 lg:grid-cols-4">
        <div className="sm:col-span-2 lg:col-span-1">
          <Logo light />
          {t.footer && <p className="mt-4 max-w-xs text-sm leading-relaxed">{t.footer}</p>}
        </div>

        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wider text-white">Servicios</h2>
          <ul className="mt-4 space-y-2.5 text-sm">
            {servicios.map((s) => (
              <li key={s.slug}>
                <Link to={`/servicios/${s.slug}`} className="hover:text-white">
                  {s.nombre}
                </Link>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wider text-white">Empresa</h2>
          <ul className="mt-4 space-y-2.5 text-sm">
            {NAV.filter((n) => n.to !== '/servicios').map((n) => (
              <li key={n.to}>
                <Link to={n.to} className="hover:text-white">
                  {n.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wider text-white">Contacto</h2>
          <ul className="mt-4 space-y-3 text-sm">
            {c.celular && (
              <li className="flex gap-2.5">
                <Phone className="mt-0.5 h-4 w-4 shrink-0 text-cyan" aria-hidden="true" />
                <a href={wa() || `tel:${c.celular}`} target="_blank" rel="noopener noreferrer" className="hover:text-white">
                  {c.celular} (WhatsApp)
                </a>
              </li>
            )}
            {c.correo && (
              <li className="flex gap-2.5">
                <Mail className="mt-0.5 h-4 w-4 shrink-0 text-cyan" aria-hidden="true" />
                <a href={`mailto:${c.correo}`} className="break-all hover:text-white">
                  {c.correo}
                </a>
              </li>
            )}
            {c.ubicacion && (
              <li className="flex gap-2.5">
                <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-cyan" aria-hidden="true" />
                {c.ubicacion}
              </li>
            )}
            {h.atencion && (
              <li className="flex gap-2.5">
                <Clock className="mt-0.5 h-4 w-4 shrink-0 text-cyan" aria-hidden="true" />
                {h.atencion}
              </li>
            )}
          </ul>
        </div>
      </div>
      <div className="border-t border-white/10">
        <div className="container-nx flex flex-col gap-2 pb-24 pt-6 text-xs text-white/50 sm:flex-row sm:justify-between sm:pb-6 sm:pr-24">
          <p>
            © {new Date().getFullYear()} {marca}. Todos los derechos reservados.
          </p>
          {site.empresa?.cobertura && <p className="max-w-md sm:text-right">{site.empresa.cobertura}</p>}
        </div>
      </div>
    </footer>
  )
}
