import { Link } from 'react-router-dom'
import { ArrowRight, Check, CheckCircle2, Bot } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import { negocioLocal } from '../lib/jsonld.js'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import ServiceCard from '../components/ServiceCard.jsx'
import PostCard from '../components/PostCard.jsx'
import ProcessSteps from '../components/ProcessSteps.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import WhatsAppIcon from '../components/WhatsAppIcon.jsx'
import { Skeleton, ErrorState } from '../components/States.jsx'
import { PROBLEM_ICONS, pick } from '../components/icons.js'
import { useSite } from '../lib/site.jsx'
import { useApi } from '../lib/api.js'
import { enlaceInterno, lista, slugify, soles } from '../lib/format.js'

function HeroChat({ texto, marca }) {
  const msgs = lista(texto)
  if (!msgs.length) return null
  return (
    <div className="relative mx-auto w-full max-w-md animate-float" aria-hidden="true">
      <div className="absolute -inset-6 rounded-[2rem] bg-gradient-to-br from-brand/25 to-cyan/25 blur-2xl" />
      <div className="card relative overflow-hidden">
        <div className="flex items-center gap-3 border-b border-line bg-mist/70 px-5 py-4">
          <span className="flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-br from-brand to-cyan text-white">
            <Bot className="h-5 w-5" />
          </span>
          <div>
            <p className="text-sm font-bold text-navy">Asistente de tu negocio</p>
            <p className="flex items-center gap-1.5 text-xs text-muted">
              <span className="h-2 w-2 rounded-full bg-emerald-500" /> En línea 24/7
            </p>
          </div>
        </div>
        <div className="space-y-3 px-5 py-5">
          {msgs.map(([quien, texto], i) => {
            const bot = quien?.toLowerCase().startsWith('asist')
            return (
              <div key={i} className={`flex ${bot ? 'justify-start' : 'justify-end'}`}>
                <p
                  className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                    bot ? 'rounded-bl-md bg-mist text-navy' : 'rounded-br-md bg-brand text-white'
                  }`}
                >
                  {texto}
                </p>
              </div>
            )
          })}
        </div>
        <div className="border-t border-line px-5 py-3 text-center text-[11px] text-muted">Ejemplo ilustrativo · {marca}</div>
      </div>
    </div>
  )
}

function Hero() {
  const { t, wa, marca, loading, portada } = useSite()
  const href = wa()
  const fondo = portada('portada_inicio')
  const puntos = lista(t.hero_puntos).map((p) => p[0])
  return (
    <section className="relative isolate overflow-hidden">
      {fondo && (
        <>
          <img
            src={fondo}
            alt=""
            aria-hidden="true"
            width="2100"
            height="1200"
            decoding="async"
            fetchPriority="high"
            className="absolute inset-0 -z-10 h-full w-full object-cover object-[70%_center] lg:object-right"
          />
          <div
            className="absolute inset-0 -z-10 bg-gradient-to-b from-white/95 via-white/92 to-white lg:bg-gradient-to-r lg:from-white/95 lg:via-white/80 lg:to-white/35"
            aria-hidden="true"
          />
        </>
      )}
      <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
      <div className="pointer-events-none absolute -top-40 right-0 h-[28rem] w-[28rem] rounded-full bg-cyan/15 blur-3xl" aria-hidden="true" />
      <div className="container-nx relative grid items-center gap-14 pb-16 pt-12 sm:pt-20 lg:grid-cols-[1.1fr_0.9fr] lg:pb-24">
        <div>
          {loading ? (
            <>
              <Skeleton className="h-7 w-64" />
              <Skeleton className="mt-6 h-14 w-full" />
              <Skeleton className="mt-3 h-14 w-4/5" />
              <Skeleton className="mt-6 h-20 w-full" />
            </>
          ) : (
            <Reveal>
              {t.hero_etiqueta && <span className="eyebrow">{t.hero_etiqueta}</span>}
              <h1 className="mt-5 text-[2.35rem] font-extrabold leading-[1.1] tracking-tight text-navy text-balance sm:text-5xl lg:text-[3.4rem]">
                {t.hero_titulo}
              </h1>
              {t.hero_subtitulo && (
                <p className="mt-6 max-w-xl text-lg leading-relaxed text-muted text-pretty">{t.hero_subtitulo}</p>
              )}
              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                {href && (
                  <a href={href} target="_blank" rel="noopener noreferrer" className="btn btn-primary px-6">
                    <WhatsAppIcon className="h-5 w-5" />
                    {t.hero_cta}
                  </a>
                )}
                {t.hero_cta_secundario && (
                  <Link to="/servicios" className="btn btn-secondary px-6">
                    {t.hero_cta_secundario} <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                )}
              </div>
              {puntos.length > 0 && (
                <ul className="mt-8 flex flex-col gap-2.5 text-[15px] text-navy/80 sm:flex-row sm:flex-wrap sm:gap-x-6">
                  {puntos.map((p) => (
                    <li key={p} className="flex items-center gap-2">
                      <CheckCircle2 className="h-5 w-5 shrink-0 text-cyan" aria-hidden="true" />
                      {p}
                    </li>
                  ))}
                </ul>
              )}
            </Reveal>
          )}
        </div>
        <HeroChat texto={t.hero_chat} marca={marca} />
      </div>
    </section>
  )
}

function ProblemCard({ titulo, problema, solucion, destino, imagen, Icon }) {
  const Contenido = (
    <>
      {imagen && (
        <img
          src={imagen}
          alt={`Ilustración: ${titulo}`}
          width="1600"
          height="900"
          loading="lazy"
          decoding="async"
          className="aspect-video w-full border-b border-line object-cover"
        />
      )}
      <div className="flex flex-1 flex-col p-6">
        <div className="flex items-start justify-between gap-3">
          <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy/5 text-navy">
            <Icon className="h-5 w-5" aria-hidden="true" />
          </span>
          {destino && (
            <ArrowRight
              className="mt-1 h-5 w-5 text-brand opacity-60 transition group-hover:translate-x-0.5 group-hover:opacity-100 group-focus-visible:opacity-100"
              aria-hidden="true"
            />
          )}
        </div>
        <h3 className="mt-4 text-lg font-bold text-navy">{titulo}</h3>
        {problema && <p className="mt-2 flex-1 leading-relaxed text-muted">{problema}</p>}
        {solucion && (
          <p className="mt-4 flex gap-2 rounded-xl bg-blue-50/70 p-3 text-[15px] font-medium leading-snug text-brand-dark">
            <Check className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
            {solucion}
          </p>
        )}
      </div>
    </>
  )
  return destino ? (
    <Link
      to={destino}
      aria-label={`${titulo}: ver cómo lo resolvemos`}
      className="card card-hover group flex h-full flex-col overflow-hidden focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
    >
      {Contenido}
    </Link>
  ) : (
    <div className="card flex h-full flex-col overflow-hidden">{Contenido}</div>
  )
}

function Problems() {
  const { t, site } = useSite()
  const items = lista(t.problemas)
  if (!items.length) return null
  return (
    <section className="bg-mist py-16 sm:py-24">
      <div className="container-nx">
        <SectionHeading title={t.problemas_titulo} subtitle={t.problemas_subtitulo} />
        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {items.map(([titulo, problema, solucion, destino], i) => (
            <Reveal key={titulo + i} delay={(i % 3) * 80} className="h-full">
              <ProblemCard
                titulo={titulo}
                problema={problema}
                solucion={solucion}
                destino={enlaceInterno(destino)}
                imagen={site.problemas_imagenes?.[slugify(titulo)]}
                Icon={pick(PROBLEM_ICONS, i)}
              />
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  )
}

function ServicesSummary() {
  const { site, t } = useSite()
  const servicios = (site.servicios || []).filter((s) => s.slug !== 'boticasalud')
  if (!servicios.length) return null
  return (
    <section className="py-16 sm:py-24">
      <div className="container-nx">
        <SectionHeading title={t.servicios_titulo} subtitle={t.servicios_subtitulo} />
        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {servicios.map((s, i) => (
            <Reveal key={s.slug} delay={(i % 3) * 80}>
              <ServiceCard s={s} />
            </Reveal>
          ))}
          <Reveal delay={160} className="h-full">
            <Link
              to="/servicios"
              className="card card-hover flex h-full min-h-48 flex-col items-center justify-center gap-3 border-dashed p-6 text-center"
            >
              <span className="text-lg font-bold text-navy">Ver todos los servicios</span>
              <span className="inline-flex items-center gap-1 text-sm font-semibold text-brand">
                Detalles, extras y plazos <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </span>
            </Link>
          </Reveal>
        </div>
        {t.servicios_nota && <p className="mx-auto mt-8 max-w-2xl text-center text-sm text-muted">{t.servicios_nota}</p>}
      </div>
    </section>
  )
}

function Process() {
  const { t } = useSite()
  if (!t.proceso_pasos) return null
  return (
    <section className="bg-mist py-16 sm:py-24">
      <div className="container-nx">
        <SectionHeading title={t.proceso_titulo} subtitle={t.proceso_subtitulo} />
        <ProcessSteps texto={t.proceso_pasos} />
      </div>
    </section>
  )
}

function ProductosEntrada() {
  const { site } = useSite()
  const entrada = (site.productos || []).filter((p) => p.precio_desde <= 1000).slice(0, 3)
  if (!entrada.length) return null
  return (
    <section className="py-16 sm:py-24">
      <div className="container-nx">
        <SectionHeading title="Empieza con poco" subtitle="Soluciones simples, de pago único, para dar el primer paso." />
        <div className="mt-12 grid gap-5 sm:grid-cols-3">
          {entrada.map((p, i) => (
            <Reveal key={p.slug} delay={i * 80}>
              <Link to={`/productos#${p.slug}`} className="card card-hover flex h-full flex-col p-6">
                <p className="text-sm text-muted">
                  desde <span className="text-3xl font-extrabold text-navy">{soles(p.precio_desde)}</span>
                </p>
                <h3 className="mt-3 text-lg font-bold text-navy">{p.nombre}</h3>
                <p className="mt-2 flex-1 leading-relaxed text-muted">{p.problema}</p>
                <span className="mt-5 inline-flex items-center gap-1 text-sm font-semibold text-brand">
                  Ver qué incluye <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </span>
              </Link>
            </Reveal>
          ))}
        </div>
        <div className="mt-8 text-center">
          <Link to="/productos" className="btn btn-secondary">
            Ver todos los productos <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>
      </div>
    </section>
  )
}

function BoticaSaludFeature() {
  const { site, t } = useSite()
  const vm = (site.servicios || []).find((s) => s.slug === 'boticasalud')
  const { data } = useApi(vm ? '/api/public/services/boticasalud' : null)
  if (!vm) return null
  const beneficios = lista(t.boticasalud_beneficios).slice(0, 4)
  const img = data?.imagenes?.[0]
  return (
    <section className="py-16 sm:py-24">
      <div className="container-nx">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-navy to-[#12306e] p-6 text-white sm:p-12">
          <div className="pointer-events-none absolute -right-20 -top-20 h-80 w-80 rounded-full bg-cyan/25 blur-3xl" aria-hidden="true" />
          <div className="relative grid items-center gap-10 lg:grid-cols-2">
            <Reveal>
              {t.boticasalud_etiqueta && (
                <span className="inline-flex rounded-full bg-white/10 px-3 py-1 text-xs font-semibold tracking-wide text-cyan">
                  {t.boticasalud_etiqueta}
                </span>
              )}
              <h2 className="mt-4 text-3xl font-extrabold tracking-tight text-balance sm:text-4xl">{t.boticasalud_titulo}</h2>
              {t.boticasalud_subtitulo && <p className="mt-4 text-lg leading-relaxed text-white/75">{t.boticasalud_subtitulo}</p>}
              {beneficios.length > 0 && (
                <ul className="mt-6 grid gap-3 sm:grid-cols-2">
                  {beneficios.map(([b]) => (
                    <li key={b} className="flex items-center gap-2 text-[15px]">
                      <CheckCircle2 className="h-5 w-5 shrink-0 text-cyan" aria-hidden="true" /> {b}
                    </li>
                  ))}
                </ul>
              )}
              <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:items-center">
                <Link to="/productos/boticasalud" className="btn btn-light px-6">
                  Conocer BoticaSalud <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
                {vm.precio_mensual != null && (
                  <p className="text-sm text-white/70">
                    desde <span className="text-lg font-bold text-white">{soles(vm.precio_mensual)}</span>/mes
                  </p>
                )}
              </div>
            </Reveal>
            {img && (
              <Reveal delay={120}>
                <img
                  src={img}
                  alt="Captura de pantalla de BoticaSalud: registro de ventas"
                  loading="lazy"
                  className="w-full rounded-2xl border border-white/15 shadow-2xl"
                />
              </Reveal>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}

function LatestNews() {
  const { t } = useSite()
  const { data, error } = useApi('/api/public/posts?size=3')
  if (error || (data && !data.items.length)) return null
  return (
    <section className="bg-mist py-16 sm:py-24">
      <div className="container-nx">
        <div className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
          <SectionHeading align="left" title={t.novedades_titulo} subtitle={t.novedades_subtitulo} />
          <Link to="/novedades" className="btn btn-secondary shrink-0">
            Ver todas <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>
        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {data
            ? data.items.map((p, i) => (
                <Reveal key={p.slug} delay={i * 80}>
                  <PostCard p={p} />
                </Reveal>
              ))
            : [0, 1, 2].map((i) => <Skeleton key={i} className="h-80" />)}
        </div>
      </div>
    </section>
  )
}

export default function Home() {
  const { site, t, error, loading } = useSite()
  if (error) return <ErrorState />
  return (
    <>
      <Seo title={t.seo_titulo_inicio} description={t.seo_inicio} jsonLd={loading ? undefined : negocioLocal(site)} />
      <Hero />
      <Problems />
      <ServicesSummary />
      <Process />
      <ProductosEntrada />
      <BoticaSaludFeature />
      <LatestNews />
      <CtaBanner />
    </>
  )
}
