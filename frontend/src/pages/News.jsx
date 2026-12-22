import { Link, useSearchParams } from 'react-router-dom'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import PageCover from '../components/PageCover.jsx'
import PostCard from '../components/PostCard.jsx'
import CtaBanner from '../components/CtaBanner.jsx'
import { Skeleton, ErrorState } from '../components/States.jsx'
import { useApi } from '../lib/api.js'
import { useSite } from '../lib/site.jsx'

const SIZE = 9

export default function News() {
  const { t, portada } = useSite()
  const [params] = useSearchParams()
  const page = Math.max(1, parseInt(params.get('pagina') || '1', 10) || 1)
  const { data, error, loading } = useApi(`/api/public/posts?page=${page}&size=${SIZE}`)

  const pageLink = (n) => (n === 1 ? '/novedades' : `/novedades?pagina=${n}`)

  return (
    <>
      <Seo title={t.novedades_titulo || 'Novedades'} description={t.seo_novedades} />
      <PageCover imagen={portada('portada_novedades')}>
        <SectionHeading as="h1" title={t.novedades_titulo} subtitle={t.novedades_subtitulo} />
      </PageCover>

      <section className="container-nx py-14 sm:py-20">
        {error ? (
          <ErrorState />
        ) : loading ? (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {[0, 1, 2].map((i) => (
              <Skeleton key={i} className="h-80" />
            ))}
          </div>
        ) : data.items.length === 0 ? (
          <p className="py-10 text-center text-lg text-muted">Aún no hay novedades publicadas. ¡Vuelve pronto!</p>
        ) : (
          <>
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {data.items.map((p, i) => (
                <Reveal key={p.slug} delay={(i % 3) * 80}>
                  <PostCard p={p} />
                </Reveal>
              ))}
            </div>
            {data.pages > 1 && (
              <nav aria-label="Paginación" className="mt-12 flex items-center justify-center gap-3">
                {page > 1 ? (
                  <Link to={pageLink(page - 1)} className="btn btn-secondary">
                    <ChevronLeft className="h-4 w-4" aria-hidden="true" /> Anteriores
                  </Link>
                ) : null}
                <span className="px-2 text-sm text-muted" aria-current="page">
                  Página {page} de {data.pages}
                </span>
                {page < data.pages ? (
                  <Link to={pageLink(page + 1)} className="btn btn-secondary">
                    Siguientes <ChevronRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                ) : null}
              </nav>
            )}
          </>
        )}
      </section>
      <CtaBanner />
    </>
  )
}
