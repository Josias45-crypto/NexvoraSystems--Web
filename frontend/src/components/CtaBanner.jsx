import { CalendarCheck } from 'lucide-react'
import Reveal from './Reveal.jsx'
import WhatsAppIcon from './WhatsAppIcon.jsx'
import { useSite } from '../lib/site.jsx'

/** CTA final hacia el diagnóstico gratis (abre WhatsApp). */
export default function CtaBanner({ title, subtitle, mensaje }) {
  const { t, wa, portada } = useSite()
  const fondo = portada('fondo_cta')
  const href = wa(mensaje)
  return (
    <section className="container-nx py-16 sm:py-24">
      <Reveal className="relative overflow-hidden rounded-3xl bg-navy px-6 py-14 text-center sm:px-12 sm:py-20">
        <div className="pointer-events-none absolute inset-0" aria-hidden="true">
          {fondo && (
            <>
              <img src={fondo} alt="" aria-hidden="true" width="2100" height="900" loading="lazy" decoding="async" className="absolute inset-0 h-full w-full object-cover" />
              <div className="absolute inset-0 bg-navy/85" />
            </>
          )}
          <div className="absolute -left-24 -top-24 h-72 w-72 rounded-full bg-brand/40 blur-3xl" />
          <div className="absolute -bottom-24 -right-16 h-72 w-72 rounded-full bg-cyan/30 blur-3xl" />
        </div>
        <div className="relative mx-auto max-w-2xl">
          <span className="mx-auto mb-5 flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10 text-cyan">
            <CalendarCheck className="h-6 w-6" aria-hidden="true" />
          </span>
          <h2 className="text-3xl font-extrabold tracking-tight text-white text-balance sm:text-4xl">
            {title || t.cta_titulo}
          </h2>
          {(subtitle || t.cta_subtitulo) && (
            <p className="mt-4 text-lg leading-relaxed text-white/75 text-pretty">{subtitle || t.cta_subtitulo}</p>
          )}
          {href && (
            <a href={href} target="_blank" rel="noopener noreferrer" className="btn btn-light mt-8 px-7">
              <WhatsAppIcon className="h-5 w-5 text-[#1fae53]" />
              {t.cta_boton || t.hero_cta}
            </a>
          )}
        </div>
      </Reveal>
    </section>
  )
}
