import { Check, X, Wrench, MessagesSquare } from 'lucide-react'
import { Link } from 'react-router-dom'
import WhatsAppIcon from './WhatsAppIcon.jsx'
import { useSite } from '../lib/site.jsx'
import { soles } from '../lib/format.js'

const lineas = (t) => (t || '').split('\n').map((l) => l.trim()).filter(Boolean)

/** Tarjeta de producto: problema, beneficios, incluye / no incluye, precio, complementos y CTA. */
export default function ProductCard({ p }) {
  const { t, wa, site } = useSite()
  const asesoria = Number(site.empresa?.asesoria_precio)
  const href = wa(`Hola, me interesa "${p.nombre}". Quiero agendar mi diagnóstico gratis.`)
  const imagenes = p.imagenes || []
  return (
    <article id={p.slug} className="card flex h-full flex-col p-6" aria-labelledby={`prod-${p.slug}`}>
      {imagenes.length > 0 && (
        <figure className="-mx-2 -mt-2 mb-5">
          <img
            src={imagenes[0]}
            alt={`Pantalla de ejemplo: ${p.nombre}`}
            width="1536"
            height="1024"
            loading="lazy"
            decoding="async"
            className="w-full rounded-xl border border-line"
          />
          {imagenes.length > 1 && (
            <div className="mt-2 grid grid-cols-2 gap-2">
              {imagenes.slice(1, 3).map((src, i) => (
                <img
                  key={src}
                  src={src}
                  alt={`Otra pantalla de ejemplo: ${p.nombre} (${i + 2})`}
                  width="1536"
                  height="1024"
                  loading="lazy"
                  decoding="async"
                  className="w-full rounded-lg border border-line"
                />
              ))}
            </div>
          )}
          <figcaption className="mt-2 text-center text-xs text-muted">Ejemplo ilustrativo</figcaption>
        </figure>
      )}
      <h3 id={`prod-${p.slug}`} className="text-xl font-extrabold tracking-tight text-navy">
        {p.nombre}
      </h3>
      <p className="mt-1 text-sm text-muted">
        desde <span className="text-2xl font-extrabold text-navy">{soles(p.precio_desde)}</span> · pago único
      </p>
      {p.problema && <p className="mt-4 font-medium leading-relaxed text-navy">{p.problema}</p>}
      <ul className="mt-4 space-y-2">
        {lineas(p.beneficios).map((b) => (
          <li key={b} className="flex gap-2.5 text-[15px] leading-snug">
            <Check className="mt-0.5 h-4 w-4 shrink-0 text-brand" aria-hidden="true" /> {b}
          </li>
        ))}
      </ul>
      <div className="mt-5 grid gap-4 border-t border-line pt-5 sm:grid-cols-2">
        <div>
          <h4 className="text-sm font-bold text-navy">Incluye</h4>
          <ul className="mt-2 space-y-1.5">
            {lineas(p.incluye).map((x) => (
              <li key={x} className="flex gap-2 text-sm leading-snug text-muted">
                <Check className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" aria-hidden="true" /> {x}
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="text-sm font-bold text-navy">No incluye</h4>
          <ul className="mt-2 space-y-1.5">
            {lineas(p.no_incluye).map((x) => (
              <li key={x} className="flex gap-2 text-sm leading-snug text-muted">
                <X className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" aria-hidden="true" /> {x}
              </li>
            ))}
          </ul>
        </div>
      </div>
      {p.nota && <p className="mt-4 text-sm text-muted">{p.nota}</p>}
      <div className="mt-5 rounded-xl bg-mist p-4 text-sm">
        <p className="font-semibold text-navy">Complementos opcionales (aparte)</p>
        <ul className="mt-2 space-y-1.5 text-muted">
          {p.mantenimiento_mensual != null && (
            <li className="flex gap-2">
              <Wrench className="mt-0.5 h-4 w-4 shrink-0 text-brand" aria-hidden="true" />
              Mantenimiento mensual: {soles(p.mantenimiento_mensual)}/mes
            </li>
          )}
          {asesoria > 0 && (
            <li className="flex gap-2">
              <MessagesSquare className="mt-0.5 h-4 w-4 shrink-0 text-brand" aria-hidden="true" />
              Asesoría: {soles(asesoria)} por sesión de 1 hora
            </li>
          )}
        </ul>
      </div>
      <div className="mt-6 flex flex-1 flex-col justify-end gap-3">
        {p.slug === 'boticasalud' && (
          <Link to="/productos/boticasalud" className="btn btn-secondary w-full">
            Ver capturas y detalle
          </Link>
        )}
        {href && (
          <a href={href} target="_blank" rel="noopener noreferrer" className="btn btn-primary w-full">
            <WhatsAppIcon className="h-5 w-5" /> {t.productos_cta || 'Agendar diagnóstico gratis'}
          </a>
        )}
      </div>
    </article>
  )
}
