import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import PageCover from '../components/PageCover.jsx'
import ProductCard from '../components/ProductCard.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import { useSite } from '../lib/site.jsx'
import { lista, soles } from '../lib/format.js'

/** Hasta este precio "desde" un producto es de entrada (se muestra primero). */
export const ENTRADA_MAX = 1000

function Grupo({ titulo, subtitulo, items }) {
  if (!items.length) return null
  return (
    <section className="container-nx py-12 sm:py-16">
      <SectionHeading align="left" title={titulo} subtitle={subtitulo} />
      <div className="mt-8 grid gap-5 lg:grid-cols-2 xl:grid-cols-3">
        {items.map((p, i) => (
          <Reveal key={p.slug} delay={(i % 3) * 80} className="h-full">
            <ProductCard p={p} />
          </Reveal>
        ))}
      </div>
    </section>
  )
}

export default function Products() {
  const { site, t, loading, error, portada } = useSite()
  const { hash } = useLocation()
  // Ancla a una tarjeta (/productos#slug): desplazamiento suave y resalte breve.
  useEffect(() => {
    if (loading || !hash) return
    const el = document.getElementById(decodeURIComponent(hash.slice(1)))
    if (!el || el.tagName !== 'ARTICLE') return
    const reducir = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const t1 = setTimeout(() => {
      el.scrollIntoView({ behavior: reducir ? 'auto' : 'smooth', block: 'center' })
      el.classList.remove('tarjeta-destacada')
      void el.offsetWidth // reinicia la animación si se vuelve a pulsar
      el.classList.add('tarjeta-destacada')
    }, 60)
    const t2 = setTimeout(() => el.classList.remove('tarjeta-destacada'), 2400)
    return () => {
      clearTimeout(t1)
      clearTimeout(t2)
    }
  }, [hash, loading])
  if (loading) return <PageLoading />
  if (error) return <ErrorState />
  const productos = site.productos || []
  const entrada = productos.filter((p) => p.precio_desde <= ENTRADA_MAX)
  const completos = productos.filter((p) => p.precio_desde > ENTRADA_MAX)
  const mant = lista(t.complemento_mantenimiento)[0]
  const aseso = lista(t.complemento_asesoria)[0]
  const precioAseso = Number(site.empresa?.asesoria_precio)
  return (
    <>
      <Seo title={t.seo_titulo_productos || 'Productos'} description={t.seo_productos} />
      <PageCover imagen={portada('portada_productos')}>
          <SectionHeading as="h1" eyebrow="Productos" title={t.productos_titulo} subtitle={t.productos_subtitulo} />
          {entrada.length > 0 && (
            <ul className="mt-8 flex flex-wrap justify-center gap-3">
              {entrada.map((p) => (
                <li key={p.slug}>
                  <a href={`#${p.slug}`} className="card card-hover block px-5 py-3 text-center">
                    <span className="block text-xs text-muted">desde</span>
                    <span className="block text-xl font-extrabold text-navy">{soles(p.precio_desde)}</span>
                    <span className="block text-sm text-muted">{p.nombre}</span>
                  </a>
                </li>
              ))}
            </ul>
          )}
      </PageCover>

      <Grupo titulo={t.productos_entrada_titulo} subtitulo={t.productos_entrada_subtitulo} items={entrada} />
      <Grupo titulo={t.productos_completos_titulo} subtitulo={t.productos_completos_subtitulo} items={completos} />

      {(mant || aseso) && (
        <section className="bg-mist py-14 sm:py-20">
          <div className="container-nx">
            <SectionHeading title={t.complementos_titulo} />
            <div className="mx-auto mt-10 grid max-w-4xl gap-5 sm:grid-cols-2">
              {mant && (
                <Reveal className="card p-6">
                  <h3 className="text-lg font-bold text-navy">{mant[0]}</h3>
                  <p className="mt-2 leading-relaxed text-muted">{mant[1]}</p>
                  <p className="mt-3 text-sm font-semibold text-navy">Precio mensual según el producto (lo ves en cada uno).</p>
                </Reveal>
              )}
              {aseso && (
                <Reveal delay={80} className="card p-6">
                  <h3 className="text-lg font-bold text-navy">{aseso[0]}</h3>
                  <p className="mt-2 leading-relaxed text-muted">{aseso[1]}</p>
                  {precioAseso > 0 && <p className="mt-3 text-sm font-semibold text-navy">{soles(precioAseso)} por sesión de 1 hora.</p>}
                </Reveal>
              )}
            </div>
          </div>
        </section>
      )}
      {t.productos_nota && <p className="mx-auto max-w-2xl px-4 pt-10 text-center text-sm text-muted">{t.productos_nota}</p>}
      <CtaBanner />
    </>
  )
}
