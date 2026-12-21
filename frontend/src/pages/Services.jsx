import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import ServiceCard from '../components/ServiceCard.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import { useSite } from '../lib/site.jsx'

export default function Services() {
  const { site, t, loading, error } = useSite()
  if (loading) return <PageLoading />
  if (error) return <ErrorState />
  const servicios = site.servicios || []
  return (
    <>
      <Seo title="Servicios" description={t.seo_servicios} />
      <section className="relative overflow-hidden border-b border-line bg-mist">
        <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
        <div className="container-nx relative py-16 sm:py-20">
          <SectionHeading as="h1" eyebrow="Servicios" title={t.servicios_titulo} subtitle={t.servicios_subtitulo} />
        </div>
      </section>
      {site.banner_servicios && (
        <div className="container-nx pt-10 sm:pt-14">
          <figure>
            <img
              src={site.banner_servicios}
              alt="Ejemplos de páginas web, tienda, asistente virtual y panel de ventas en laptop, celular y tablet"
              width="1672"
              height="941"
              decoding="async"
              fetchPriority="high"
              className="aspect-[16/9] w-full rounded-2xl border border-line object-cover shadow-lg shadow-brand/10"
            />
            <figcaption className="mt-2 text-center text-xs text-muted">Ejemplo ilustrativo</figcaption>
          </figure>
        </div>
      )}
      <section className="container-nx py-10 sm:py-14">
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {servicios.map((s, i) => (
            <Reveal key={s.slug} delay={(i % 3) * 80}>
              <ServiceCard s={s} detailed />
            </Reveal>
          ))}
        </div>
        {t.servicios_nota && <p className="mx-auto mt-10 max-w-2xl text-center text-sm text-muted">{t.servicios_nota}</p>}
      </section>
      <CtaBanner />
    </>
  )
}
