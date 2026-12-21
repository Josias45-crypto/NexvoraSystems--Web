import Reveal from './Reveal.jsx'
import { lista } from '../lib/format.js'

export default function ProcessSteps({ texto }) {
  const pasos = lista(texto)
  if (!pasos.length) return null
  return (
    <ol className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      {pasos.map(([titulo, desc], i) => (
        <Reveal as="li" key={titulo + i} delay={(i % 3) * 80} className="card relative p-6">
          <span
            className="flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-br from-brand to-cyan text-sm font-bold text-white"
            aria-hidden="true"
          >
            {i + 1}
          </span>
          <h3 className="mt-4 text-lg font-bold text-navy">
            <span className="sr-only">Paso {i + 1}: </span>
            {titulo}
          </h3>
          {desc && <p className="mt-2 leading-relaxed text-muted">{desc}</p>}
        </Reveal>
      ))}
    </ol>
  )
}
