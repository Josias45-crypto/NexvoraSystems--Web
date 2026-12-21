import { Link } from 'react-router-dom'
import { ArrowRight, Code2 } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import { VALUE_ICONS, pick } from '../components/icons.js'
import { useSite } from '../lib/site.jsx'
import { iniciales, lista, parrafos } from '../lib/format.js'

function FounderPhoto({ f }) {
  if (f.foto_url) {
    return (
      <img
        src={f.foto_url}
        alt={`Foto de ${f.nombre}${f.cargo ? `, ${f.cargo}` : ''}`}
        loading="lazy"
        decoding="async"
        className="aspect-[4/5] w-full rounded-3xl object-cover shadow-xl"
      />
    )
  }
  // Placeholder elegante mientras no se suba la foto (Media uso="foto_perfil").
  return (
    <div
      role="img"
      aria-label={`Espacio para la foto de ${f.nombre || 'nuestro fundador'}`}
      className="relative flex aspect-[4/5] w-full items-center justify-center overflow-hidden rounded-3xl bg-gradient-to-br from-navy via-[#14316f] to-brand shadow-xl"
    >
      <div className="absolute -right-16 -top-16 h-56 w-56 rounded-full bg-cyan/30 blur-3xl" aria-hidden="true" />
      <div className="bg-grid absolute inset-0 opacity-40 invert" aria-hidden="true" />
      <span className="relative flex h-32 w-32 items-center justify-center rounded-full border border-white/20 bg-white/10 text-5xl font-extrabold text-white backdrop-blur">
        {iniciales(f.nombre) || 'N'}
      </span>
    </div>
  )
}

export default function About() {
  const { site, t, loading, error, marca } = useSite()
  if (loading) return <PageLoading />
  if (error) return <ErrorState />
  const f = site.fundador || {}
  const historia = parrafos(f.historia || f.bio)
  const valores = lista(t.nosotros_valores)
  const stack = (f.stack || '').split(',').map((x) => x.trim()).filter(Boolean)

  return (
    <>
      <Seo title="Nosotros" description={t.seo_nosotros} image={f.foto_url} />
      <section className="relative overflow-hidden border-b border-line bg-mist">
        <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
        <div className="container-nx relative py-16 sm:py-20">
          <SectionHeading as="h1" eyebrow={`Sobre ${marca}`} title={t.nosotros_titulo} subtitle={t.nosotros_intro} />
        </div>
      </section>

      <section className="container-nx grid items-start gap-10 py-16 sm:py-24 lg:grid-cols-[0.8fr_1.2fr] lg:gap-16">
        <Reveal className="mx-auto w-full max-w-sm lg:sticky lg:top-24">
          <FounderPhoto f={f} />
        </Reveal>
        <Reveal delay={100}>
          <span className="eyebrow">Fundador</span>
          <h2 className="mt-4 text-3xl font-extrabold tracking-tight text-navy sm:text-4xl">{f.nombre}</h2>
          {f.cargo && <p className="mt-1 text-lg font-medium text-brand">{f.cargo}</p>}
          <div className="mt-6 space-y-5 text-[17px] leading-8 text-navy/80">
            {historia.map((p, i) => (
              <p key={i}>{p}</p>
            ))}
          </div>
          {stack.length > 0 && (
            <div className="mt-8">
              <h3 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-muted">
                <Code2 className="h-4 w-4" aria-hidden="true" /> Tecnologías
              </h3>
              <ul className="mt-3 flex flex-wrap gap-2">
                {stack.map((x) => (
                  <li key={x} className="rounded-full border border-line bg-white px-3 py-1 text-sm font-medium text-navy">
                    {x}
                  </li>
                ))}
              </ul>
            </div>
          )}
          <Link to="/servicios" className="btn btn-secondary mt-10">
            Ver lo que hacemos <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </Reveal>
      </section>

      {valores.length > 0 && (
        <section className="bg-mist py-16 sm:py-24">
          <div className="container-nx">
            <SectionHeading title={t.nosotros_valores_titulo} />
            <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
              {valores.map(([titulo, desc], i) => {
                const Icon = pick(VALUE_ICONS, i)
                return (
                  <Reveal key={titulo + i} delay={i * 80} className="card p-6">
                    <Icon className="h-6 w-6 text-brand" aria-hidden="true" />
                    <h3 className="mt-4 text-lg font-bold text-navy">{titulo}</h3>
                    {desc && <p className="mt-2 leading-relaxed text-muted">{desc}</p>}
                  </Reveal>
                )
              })}
            </div>
          </div>
        </section>
      )}

      <CtaBanner />
    </>
  )
}
