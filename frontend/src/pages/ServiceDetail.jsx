import { Link, Navigate, useParams } from 'react-router-dom'
import { ArrowLeft, Check, Clock, PlusCircle, Wallet, Info } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import { servicio as servicioLd } from '../lib/jsonld.js'
import Reveal from '../components/Reveal.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import WhatsAppIcon from '../components/WhatsAppIcon.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import { serviceIcon } from '../components/icons.js'
import { ServiceImage } from '../components/ServiceCard.jsx'
import NotFound from './NotFound.jsx'
import { useApi } from '../lib/api.js'
import { useSite } from '../lib/site.jsx'
import { items, soles } from '../lib/format.js'

export function PriceBox({ s, children }) {
  const { site } = useSite()
  return (
    <div className="card p-6 sm:p-7">
      <p className="text-sm font-medium text-muted">Versión básica desde</p>
      <p className="mt-1 text-4xl font-extrabold tracking-tight text-navy">{soles(s.precio_unico)}</p>
      {s.nota_precio && <p className="mt-3 text-[15px] leading-relaxed text-muted">{s.nota_precio}</p>}
      <ul className="mt-6 space-y-3 border-t border-line pt-5 text-[15px]">
        {s.plazo && (
          <li className="flex gap-3">
            <Clock className="h-5 w-5 shrink-0 text-brand" aria-hidden="true" />
            <span>
              <span className="font-semibold">Plazo referencial:</span> {s.plazo}
            </span>
          </li>
        )}
        {site.empresa?.formas_pago && (
          <li className="flex gap-3">
            <Wallet className="h-5 w-5 shrink-0 text-brand" aria-hidden="true" />
            <span>
              <span className="font-semibold">Formas de pago:</span> {site.empresa.formas_pago}
            </span>
          </li>
        )}
      </ul>
      {children}
    </div>
  )
}

export function ExtrasList({ extras, nota }) {
  if (!extras?.length) return null
  return (
    <div>
      <h2 className="text-2xl font-bold tracking-tight text-navy">Extras disponibles</h2>
      <p className="mt-2 text-muted">Súmalos solo si los necesitas.</p>
      <ul className="mt-6 divide-y divide-line overflow-hidden rounded-2xl border border-line bg-white">
        {extras.map((e) => (
          <li key={e.id} className="flex items-center justify-between gap-4 px-5 py-4">
            <span className="flex items-center gap-3">
              <PlusCircle className="h-5 w-5 shrink-0 text-cyan" aria-hidden="true" />
              {e.nombre}
            </span>
            <span className="shrink-0 font-semibold text-navy">+{soles(e.precio)}</span>
          </li>
        ))}
      </ul>
      {nota && (
        <p className="mt-3 flex gap-2 text-sm text-muted">
          <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" /> {nota}
        </p>
      )}
    </div>
  )
}

export default function ServiceDetail() {
  const { slug } = useParams()
  const { t, wa, site } = useSite()
  const { data: s, error, loading } = useApi(`/api/public/services/${slug}`)

  if (slug === 'boticasalud') return <Navigate to="/productos/boticasalud" replace />
  if (loading) return <PageLoading />
  if (error?.status === 404) return <NotFound />
  if (error || !s) return <ErrorState />

  const Icon = serviceIcon(s.slug)
  const incluye = items(s.incluye_basico)
  const href = wa(`Hola, me interesa el servicio "${s.nombre}". Quiero agendar mi diagnóstico gratis.`)

  return (
    <>
      <Seo title={s.nombre} description={`${s.descripcion} Desde ${soles(s.precio_unico)}.`} jsonLd={servicioLd(s, site)} />
      <section className="relative overflow-hidden border-b border-line bg-mist">
        <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
        <div className="container-nx relative py-12 sm:py-16">
          <Link to="/servicios" className="inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-brand">
            <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Todos los servicios
          </Link>
          <Reveal className="mt-6 flex flex-col gap-5 sm:flex-row sm:items-center">
            <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-brand to-cyan text-white shadow-lg shadow-brand/25">
              <Icon className="h-7 w-7" aria-hidden="true" />
            </span>
            <div>
              <h1 className="text-3xl font-extrabold tracking-tight text-navy text-balance sm:text-4xl">{s.nombre}</h1>
              {s.descripcion && <p className="mt-2 max-w-2xl text-lg text-muted">{s.descripcion}</p>}
            </div>
          </Reveal>
        </div>
      </section>

      <section className="container-nx grid gap-10 py-12 sm:py-16 lg:grid-cols-[1fr_380px] lg:gap-14">
        <div className="space-y-12">
          <ServiceImage src={s.imagenes?.[0]} nombre={s.nombre} eager />
          {incluye.length > 0 && (
            <Reveal>
              <h2 className="text-2xl font-bold tracking-tight text-navy">Qué incluye la versión básica</h2>
              <ul className="mt-6 grid gap-3 sm:grid-cols-2">
                {incluye.map((it) => (
                  <li key={it} className="card flex gap-3 p-4">
                    <Check className="mt-0.5 h-5 w-5 shrink-0 text-brand" aria-hidden="true" />
                    <span className="leading-relaxed">{it}</span>
                  </li>
                ))}
              </ul>
            </Reveal>
          )}
          <Reveal>
            <ExtrasList extras={s.extras} nota={s.extras?.some((e) => /whatsapp/i.test(e.nombre)) ? t.servicio_extras_nota : null} />
          </Reveal>
        </div>

        <aside className="lg:sticky lg:top-24 lg:self-start">
          <PriceBox s={s}>
            {href && (
              <a href={href} target="_blank" rel="noopener noreferrer" className="btn btn-primary mt-6 w-full">
                <WhatsAppIcon className="h-5 w-5" /> {t.hero_cta}
              </a>
            )}
            {t.servicios_nota && <p className="mt-4 text-xs leading-relaxed text-muted">{t.servicios_nota}</p>}
          </PriceBox>
        </aside>
      </section>

      <CtaBanner
        title={t.servicio_cta_titulo}
        subtitle={t.servicio_cta_subtitulo}
        mensaje={`Hola, me interesa el servicio "${s.nombre}". Quiero agendar mi diagnóstico gratis.`}
      />
    </>
  )
}
