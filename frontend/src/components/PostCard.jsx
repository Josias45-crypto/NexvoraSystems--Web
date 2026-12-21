import { Link } from 'react-router-dom'
import { ArrowRight, Newspaper } from 'lucide-react'
import { fecha } from '../lib/format.js'

export default function PostCard({ p }) {
  return (
    <Link to={`/novedades/${p.slug}`} className="card card-hover group flex h-full flex-col overflow-hidden">
      <div className="relative aspect-[16/9] overflow-hidden bg-gradient-to-br from-navy via-[#13306b] to-brand">
        {p.imagen_url ? (
          <img
            src={p.imagen_url}
            alt={`Portada de la novedad: ${p.titulo}`}
            loading="lazy"
            decoding="async"
            className="h-full w-full object-cover transition duration-500 group-hover:scale-[1.03]"
          />
        ) : (
          <div className="flex h-full items-center justify-center">
            <div className="absolute -right-10 -top-10 h-40 w-40 rounded-full bg-cyan/30 blur-2xl" aria-hidden="true" />
            <Newspaper className="relative h-10 w-10 text-white/80" aria-hidden="true" />
          </div>
        )}
      </div>
      <div className="flex flex-1 flex-col p-6">
        <div className="flex flex-wrap items-center gap-2 text-xs font-medium text-muted">
          {p.etiqueta && <span className="eyebrow py-0.5">{p.etiqueta}</span>}
          <time dateTime={p.fecha}>{fecha(p.fecha)}</time>
        </div>
        <h3 className="mt-3 text-lg font-bold leading-snug text-navy">{p.titulo}</h3>
        {p.resumen && <p className="mt-2 line-clamp-3 flex-1 leading-relaxed text-muted">{p.resumen}</p>}
        <span className="mt-5 inline-flex items-center gap-1 text-sm font-semibold text-brand">
          Leer más <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" aria-hidden="true" />
        </span>
      </div>
    </Link>
  )
}
