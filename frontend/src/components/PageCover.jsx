/**
 * Franja de título de una página con imagen de portada opcional detrás.
 * La imagen va suave y bajo un degradado que garantiza la lectura del texto; sin imagen se ve como siempre
 * (fondo claro con cuadrícula). La portada está a la vista al cargar: se pide con prioridad (no lazy).
 */
export default function PageCover({ imagen, children, className = '', innerClassName = 'py-16 sm:py-20' }) {
  return (
    <section className={`relative isolate overflow-hidden border-b border-line bg-mist ${className}`}>
      {imagen && (
        <>
          <img
            src={imagen}
            alt=""
            aria-hidden="true"
            width="2100"
            height="700"
            decoding="async"
            fetchPriority="high"
            className="absolute inset-0 -z-10 h-full w-full object-cover object-center"
          />
          <div
            className="absolute inset-0 -z-10 bg-gradient-to-b from-mist/95 via-mist/85 to-mist/95 sm:from-mist/90 sm:via-mist/75 sm:to-mist/95"
            aria-hidden="true"
          />
        </>
      )}
      <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
      <div className={`container-nx relative ${innerClassName}`}>{children}</div>
    </section>
  )
}
