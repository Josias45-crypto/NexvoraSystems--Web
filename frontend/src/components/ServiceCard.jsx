import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { serviceIcon } from './icons.js'
import { soles } from '../lib/format.js'

export function serviceHref(slug) {
  return slug === 'boticasalud' ? '/productos/boticasalud' : `/servicios/${slug}`
}

export default function ServiceCard({ s, detailed = false }) {
  const Icon = serviceIcon(s.slug)
  return (
    <Link
      to={serviceHref(s.slug)}
      className="card card-hover group flex h-full flex-col p-6"
      aria-label={`${s.nombre}: ver detalle`}
    >
      <div className="flex items-start justify-between gap-4">
        <span className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-brand/10 to-cyan/15 text-brand">
          <Icon className="h-6 w-6" aria-hidden="true" />
        </span>
        {s.slug === 'boticasalud' && <span className="eyebrow">Producto</span>}
      </div>
      <h3 className="mt-5 text-lg font-bold text-navy">{s.nombre}</h3>
      {s.descripcion && <p className="mt-2 flex-1 leading-relaxed text-muted">{s.descripcion}</p>}
      {detailed && s.plazo && <p className="mt-3 text-sm text-muted">Plazo referencial: {s.plazo}</p>}
      <div className="mt-6 flex items-end justify-between gap-3 border-t border-line pt-4">
        {s.precio_unico != null ? (
          <p className="text-sm text-muted">
            desde <span className="text-xl font-extrabold text-navy">{soles(s.precio_unico)}</span>
          </p>
        ) : (
          <span />
        )}
        <span className="inline-flex items-center gap-1 text-sm font-semibold text-brand">
          Ver más <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" aria-hidden="true" />
        </span>
      </div>
    </Link>
  )
}
