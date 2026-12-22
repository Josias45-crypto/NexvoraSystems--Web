import { Link, useParams } from 'react-router-dom'
import Markdown from '../components/Markdown.jsx'
import { ArrowLeft } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import { articulo } from '../lib/jsonld.js'
import { useSite } from '../lib/site.jsx'
import Reveal from '../components/Reveal.jsx'
import PageCover from '../components/PageCover.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import NotFound from './NotFound.jsx'
import { useApi } from '../lib/api.js'
import { fecha } from '../lib/format.js'

export default function NewsDetail() {
  const { slug } = useParams()
  const { data: p, error, loading } = useApi(`/api/public/posts/${slug}`)
  const { site } = useSite()

  if (loading) return <PageLoading />
  if (error?.status === 404) return <NotFound />
  if (error || !p) return <ErrorState />

  return (
    <>
      <Seo title={p.titulo} description={p.resumen} image={p.imagen_url} type="article" jsonLd={articulo(p, site)} />
      <article>
        <PageCover inicio="portada_articulo" lado="izquierda" innerClassName="max-w-3xl py-12 sm:py-16">
          <div>
            <Link to="/novedades" className="inline-flex items-center gap-1.5 text-sm font-medium text-white/75 hover:text-white">
              <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Todas las novedades
            </Link>
            <Reveal className="mt-6">
              <div className="flex flex-wrap items-center gap-3 text-sm text-white/75">
                {p.etiqueta && <span className="eyebrow eyebrow-light">{p.etiqueta}</span>}
                <time dateTime={p.fecha}>{fecha(p.fecha)}</time>
              </div>
              <h1 className="mt-4 text-3xl font-extrabold leading-tight tracking-tight text-white text-balance sm:text-[2.6rem]">
                {p.titulo}
              </h1>
              {p.resumen && <p className="mt-4 text-lg leading-relaxed text-white/80">{p.resumen}</p>}
            </Reveal>
          </div>
        </PageCover>
        <div className="container-nx max-w-3xl py-12 sm:py-16">
          {p.imagen_url && (
            <img src={p.imagen_url} alt={`Imagen de la novedad: ${p.titulo}`} decoding="async" fetchPriority="high" className="mb-10 w-full rounded-2xl border border-line object-cover" />
          )}
          <div className="prose-nx">
            <Markdown>{p.contenido}</Markdown>
          </div>
        </div>
      </article>
      <CtaBanner />
    </>
  )
}
