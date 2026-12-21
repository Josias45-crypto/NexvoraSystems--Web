import { Check, CheckCircle2 } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import WhatsAppIcon from '../components/WhatsAppIcon.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import { BENEFIT_ICONS, pick } from '../components/icons.js'
import { PriceBox, ExtrasList } from './ServiceDetail.jsx'
import NotFound from './NotFound.jsx'
import { useApi } from '../lib/api.js'
import { useSite } from '../lib/site.jsx'
import { items, lista, soles } from '../lib/format.js'

const MENSAJE = 'Hola, me interesa BoticaSalud para mi negocio. Quiero agendar mi diagnóstico gratis.'

export default function BoticaSalud() {
  const { t, wa } = useSite()
  const { data: s, error, loading } = useApi('/api/public/services/boticasalud')

  if (loading) return <PageLoading />
  if (error?.status === 404) return <NotFound />
  if (error || !s) return <ErrorState />

  const beneficios = lista(t.boticasalud_beneficios)
  const incluye = items(s.incluye_basico)
  const href = wa(MENSAJE)
  const [principal, ...resto] = s.imagenes || []

  return (
    <>
      <Seo title={t.seo_titulo_boticasalud || "BoticaSalud"} description={t.seo_boticasalud} image={principal} />

      <section className="relative overflow-hidden bg-navy text-white">
        <div className="pointer-events-none absolute inset-0" aria-hidden="true">
          <div className="absolute -left-32 top-0 h-96 w-96 rounded-full bg-brand/40 blur-3xl" />
          <div className="absolute -right-24 bottom-0 h-96 w-96 rounded-full bg-cyan/25 blur-3xl" />
        </div>
        <div className="container-nx relative grid items-center gap-12 py-16 sm:py-20 lg:grid-cols-2">
          <Reveal>
            {t.boticasalud_etiqueta && (
              <span className="inline-flex rounded-full bg-white/10 px-3 py-1 text-xs font-semibold tracking-wide text-cyan">
                {t.boticasalud_etiqueta}
              </span>
            )}
            <h1 className="mt-4 text-[2.2rem] font-extrabold leading-tight tracking-tight text-balance sm:text-5xl">
              {t.boticasalud_titulo}
            </h1>
            {t.boticasalud_subtitulo && <p className="mt-5 text-lg leading-relaxed text-white/75">{t.boticasalud_subtitulo}</p>}
            {t.boticasalud_para_quien && (
              <p className="mt-5 flex items-center gap-2 text-[15px] text-white/90">
                <CheckCircle2 className="h-5 w-5 shrink-0 text-cyan" aria-hidden="true" />
                {t.boticasalud_para_quien}
              </p>
            )}
            <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:items-center">
              {href && (
                <a href={href} target="_blank" rel="noopener noreferrer" className="btn btn-light px-6">
                  <WhatsAppIcon className="h-5 w-5 text-[#1fae53]" /> {t.boticasalud_cta || t.hero_cta}
                </a>
              )}
              <p className="text-sm text-white/70">
                {soles(s.precio_unico)} pago único
                {s.precio_mensual != null && <> o {soles(s.precio_mensual)}/mes</>}
              </p>
            </div>
          </Reveal>
          {principal && (
            <Reveal delay={120}>
              <img
                src={principal}
                alt="Pantalla de ejemplo de BoticaSalud: caja de una farmacia"
                className="w-full rounded-2xl border border-white/15 shadow-2xl"
              />
              <p className="mt-2 text-center text-xs text-white/60">Ejemplo ilustrativo</p>
            </Reveal>
          )}
        </div>
      </section>

      {beneficios.length > 0 && (
        <section className="py-16 sm:py-24">
          <div className="container-nx">
            <SectionHeading title={t.boticasalud_beneficios_titulo} />
            <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {beneficios.map(([titulo, desc], i) => {
                const Icon = pick(BENEFIT_ICONS, i)
                return (
                  <Reveal key={titulo + i} delay={(i % 3) * 80} className="card p-6">
                    <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-brand/10 to-cyan/15 text-brand">
                      <Icon className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <h3 className="mt-4 text-lg font-bold text-navy">{titulo}</h3>
                    {desc && <p className="mt-2 leading-relaxed text-muted">{desc}</p>}
                  </Reveal>
                )
              })}
            </div>
          </div>
        </section>
      )}

      {resto.length > 0 && (
        <section className="bg-mist py-16 sm:py-20">
          <div className="container-nx grid gap-6">
            {resto.map((src, i) => (
              <Reveal key={src}>
                <img
                  src={src}
                  alt={`Pantalla de ejemplo de BoticaSalud ${i + 2}: inventario y control del negocio`}
                  loading="lazy"
                  className="mx-auto w-full max-w-4xl rounded-2xl border border-line shadow-xl"
                />
                <p className="mt-2 text-center text-xs text-muted">Ejemplo ilustrativo</p>
              </Reveal>
            ))}
          </div>
        </section>
      )}

      <section className="container-nx grid gap-10 py-16 sm:py-20 lg:grid-cols-[1fr_380px] lg:gap-14">
        <div className="space-y-12">
          {incluye.length > 0 && (
            <Reveal>
              <h2 className="text-2xl font-bold tracking-tight text-navy">Qué incluye</h2>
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
            <ExtrasList extras={s.extras} />
          </Reveal>
        </div>
        <aside className="lg:sticky lg:top-24 lg:self-start">
          <PriceBox s={s}>
            {href && (
              <a href={href} target="_blank" rel="noopener noreferrer" className="btn btn-primary mt-6 w-full">
                <WhatsAppIcon className="h-5 w-5" /> {t.boticasalud_cta || t.hero_cta}
              </a>
            )}
          </PriceBox>
        </aside>
      </section>

      <CtaBanner mensaje={MENSAJE} />
    </>
  )
}
