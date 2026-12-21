import Reveal from './Reveal.jsx'

export default function SectionHeading({ eyebrow, title, subtitle, align = 'center', as: H = 'h2' }) {
  if (!title && !subtitle) return null
  const center = align === 'center'
  return (
    <Reveal className={`max-w-2xl ${center ? 'mx-auto text-center' : ''}`}>
      {eyebrow && <span className="eyebrow mb-4">{eyebrow}</span>}
      {title && (
        <H className="text-3xl font-extrabold tracking-tight text-navy text-balance sm:text-4xl">{title}</H>
      )}
      {subtitle && <p className="mt-4 text-lg leading-relaxed text-muted text-pretty">{subtitle}</p>}
    </Reveal>
  )
}
