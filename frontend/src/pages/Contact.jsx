import { useState } from 'react'
import { Mail, MapPin, Phone, Clock, Zap } from 'lucide-react'
import Seo from '../components/Seo.jsx'
import Reveal from '../components/Reveal.jsx'
import SectionHeading from '../components/SectionHeading.jsx'
import WhatsAppIcon from '../components/WhatsAppIcon.jsx'
import { PageLoading, ErrorState } from '../components/States.jsx'
import { useSite } from '../lib/site.jsx'

const VACIO = { nombre: '', celular: '', negocio: '', mensaje: '' }

function armarMensaje(f) {
  return [
    `Hola, soy ${f.nombre.trim()}${f.negocio.trim() ? ` de ${f.negocio.trim()}` : ''}.`,
    f.mensaje.trim(),
    `Mi celular: ${f.celular.trim()}`,
    'Quiero agendar mi diagnóstico gratis.',
  ]
    .filter(Boolean)
    .join('\n\n')
}

function Field({ id, label, error, children, hint }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold text-navy">
        {label}
      </label>
      {children}
      {hint && !error && <p className="mt-1 text-xs text-muted">{hint}</p>}
      {error && (
        <p id={`${id}-error`} className="mt-1 text-sm font-medium text-red-600">
          {error}
        </p>
      )}
    </div>
  )
}

export default function Contact() {
  const { site, t, wa, loading, error } = useSite()
  const [f, setF] = useState(VACIO)
  const [errores, setErrores] = useState({})

  if (loading) return <PageLoading />
  if (error) return <ErrorState />

  const c = site.contacto || {}
  const h = site.horario || {}
  const set = (k) => (e) => setF((v) => ({ ...v, [k]: e.target.value }))

  function onSubmit(e) {
    e.preventDefault()
    const err = {}
    if (f.nombre.trim().length < 2) err.nombre = 'Escribe tu nombre.'
    if (f.celular.replace(/\D/g, '').length < 9) err.celular = 'Escribe un celular válido (9 dígitos).'
    if (f.mensaje.trim().length < 5) err.mensaje = 'Cuéntanos brevemente qué necesitas.'
    setErrores(err)
    if (Object.keys(err).length) {
      document.getElementById(Object.keys(err)[0])?.focus()
      return
    }
    const url = wa(armarMensaje(f))
    if (url) window.open(url, '_blank', 'noopener,noreferrer')
  }

  const inputProps = (k) => ({
    id: k,
    name: k,
    value: f[k],
    onChange: set(k),
    'aria-invalid': Boolean(errores[k]),
    'aria-describedby': errores[k] ? `${k}-error` : undefined,
    className: 'input',
  })

  const datos = [
    c.celular && { Icon: Phone, label: 'Celular / WhatsApp', value: c.celular, href: wa() },
    c.correo && { Icon: Mail, label: 'Correo', value: c.correo, href: `mailto:${c.correo}` },
    c.ubicacion && { Icon: MapPin, label: 'Ubicación', value: c.ubicacion },
    h.atencion && { Icon: Clock, label: 'Horario de atención', value: h.atencion },
    h.respuesta && { Icon: Zap, label: 'Tiempo de respuesta', value: h.respuesta },
  ].filter(Boolean)

  return (
    <>
      <Seo title="Contacto" description={t.seo_contacto} />
      <section className="relative overflow-hidden border-b border-line bg-mist">
        <div className="bg-grid pointer-events-none absolute inset-0" aria-hidden="true" />
        <div className="container-nx relative py-16 sm:py-20">
          <SectionHeading as="h1" eyebrow="Contacto" title={t.contacto_titulo} subtitle={t.contacto_subtitulo} />
        </div>
      </section>

      <section className="container-nx grid gap-10 py-14 sm:py-20 lg:grid-cols-[1.25fr_0.75fr] lg:gap-14">
        <Reveal>
          <form onSubmit={onSubmit} noValidate className="card space-y-5 p-6 sm:p-8" aria-labelledby="form-titulo">
            <div>
              <h2 id="form-titulo" className="text-xl font-bold text-navy">
                {t.hero_cta}
              </h2>
              <p className="mt-1 text-sm text-muted">
                Al enviar se abrirá WhatsApp con tu mensaje listo. Solo tienes que darle a enviar.
              </p>
            </div>
            <div className="grid gap-5 sm:grid-cols-2">
              <Field id="nombre" label="Nombre *" error={errores.nombre}>
                <input {...inputProps('nombre')} autoComplete="name" required placeholder="Tu nombre" />
              </Field>
              <Field id="celular" label="Celular *" error={errores.celular}>
                <input
                  {...inputProps('celular')}
                  type="tel"
                  inputMode="tel"
                  autoComplete="tel"
                  required
                  placeholder="9XX XXX XXX"
                />
              </Field>
            </div>
            <Field id="negocio" label="Negocio" error={errores.negocio} hint="Opcional: nombre o rubro de tu negocio.">
              <input {...inputProps('negocio')} autoComplete="organization" placeholder="Ej. Botica San Juan" />
            </Field>
            <Field id="mensaje" label="¿Qué necesitas? *" error={errores.mensaje}>
              <textarea
                {...inputProps('mensaje')}
                rows={5}
                required
                placeholder="Ej. Quiero que un asistente responda los mensajes de WhatsApp de mi negocio."
              />
            </Field>
            <button type="submit" className="btn btn-primary w-full sm:w-auto sm:px-8">
              <WhatsAppIcon className="h-5 w-5" /> Enviar por WhatsApp
            </button>
          </form>
        </Reveal>

        <Reveal delay={100} as="aside" aria-label="Datos de contacto">
          <ul className="space-y-3">
            {datos.map(({ Icon, label, value, href }) => (
              <li key={label} className="card flex gap-4 p-5">
                <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand/10 to-cyan/15 text-brand">
                  <Icon className="h-5 w-5" aria-hidden="true" />
                </span>
                <div className="min-w-0">
                  <p className="text-sm text-muted">{label}</p>
                  {href ? (
                    <a
                      href={href}
                      {...(href.startsWith('http') ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
                      className="break-words font-semibold text-navy hover:text-brand"
                    >
                      {value}
                    </a>
                  ) : (
                    <p className="font-semibold text-navy">{value}</p>
                  )}
                </div>
              </li>
            ))}
          </ul>
          {site.empresa?.cobertura && <p className="mt-5 text-sm leading-relaxed text-muted">{site.empresa.cobertura}</p>}
        </Reveal>
      </section>
    </>
  )
}
