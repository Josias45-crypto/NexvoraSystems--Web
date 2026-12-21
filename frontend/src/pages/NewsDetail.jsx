import { Link, useParams } from 'react-router-dom'
import Markdown from 'react-markdown'
import { ArrowLeft } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import NotFound from './NotFound.jsx'
import { useApi } from '../lib/api.js'
import { fecha } from '../lib/format.js'

const mdComponents = {
  a: ({ href = '', children, ...props }) => {
    if (href.startsWith('/')) return <Link to={href}>{children}</Link>
    return (
      <a href={href} target="_blank" rel="noopener noreferrer" {...props}>
        {children}
      </a>
    )
  },
  // El título del post es el h1; los "#" del markdown bajan a h2.
  h1: ({ children }) => <h2>{children}</h2>,
}

export default function NewsDetail() {
  const { slug } = useParams()
  const { data: p, error, loading } = useApi(`/api/public/posts/${slug}`)

  if (loading) return <PageLoading />
  if (error?.status === 404) return <NotFound />
  if (error || !p) return <ErrorState />

  return (
    <>
      <Seo title={p.titulo} description={p.resumen} image={p.imagen_url} type="article" />
      <article>
        <header className="relative overflow-hidden border-b border-line bg-mist">
          <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
          <div className="container-nx relative max-w-3xl py-12 sm:py-16">
            <Link to="/novedades" className="inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-brand">
              <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Todas las novedades
            </Link>
            <Reveal className="mt-6">
              <div className="flex flex-wrap items-center gap-3 text-sm text-muted">
                {p.etiqueta && <span className="eyebrow">{p.etiqueta}</span>}
                <time dateTime={p.fecha}>{fecha(p.fecha)}</time>
              </div>
              <h1 className="mt-4 text-3xl font-extrabold leading-tight tracking-tight text-navy text-balance sm:text-[2.6rem]">
                {p.titulo}
              </h1>
              {p.resumen && <p className="mt-4 text-lg leading-relaxed text-muted">{p.resumen}</p>}
            </Reveal>
          </div>
        </header>
        <div className="container-nx max-w-3xl py-12 sm:py-16">
          {p.imagen_url && (
            <img src={p.imagen_url} alt="" className="mb-10 w-full rounded-2xl border border-line object-cover" />
          )}
          <div className="prose-nx">
            <Markdown components={mdComponents}>{p.contenido}</Markdown>
          </div>
        </div>
      </article>
      <CtaBanner />
    </>
  )
}
