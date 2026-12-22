import Reveal from './Reveal.jsx'

export default function SectionHeading({ eyebrow, title, subtitle, align = 'center', as: H = 'h2', light = false }) {
  if (!title && !subtitle) return null
  const center = align === 'center'
  return (
    <Reveal className={`max-w-2xl ${center ? 'mx-auto text-center' : ''}`}>
      {eyebrow && <span className={`eyebrow mb-4 ${light ? 'eyebrow-light' : ''}`}>{eyebrow}</span>}
      {title && (
        <H className={`text-3xl font-extrabold tracking-tight text-balance sm:text-4xl ${light ? 'text-white' : 'text-navy'}`}>{title}</H>
      )}
      {subtitle && <p className={`mt-4 text-lg leading-relaxed text-pretty ${light ? 'text-white/80' : 'text-muted'}`}>{subtitle}</p>}
    </Reveal>
  )
}
