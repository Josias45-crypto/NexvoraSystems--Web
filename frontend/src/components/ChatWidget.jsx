import { useCallback, useEffect, useRef, useState } from 'react'
import { RotateCcw, Send, X } from 'lucide-react'
import Markdown from './Markdown.jsx'
import WhatsAppIcon from './WhatsAppIcon.jsx'
import { useSite } from '../lib/site.jsx'

/**
 * Asistente de ventas con IA (fase 4). Vive en el Layout, fuera de <Outlet/>, así que su estado
 * persiste al navegar. Sesión e historial en sessionStorage (se borran al cerrar la pestaña).
 * La salida del bot se muestra con <Markdown/> (sanitizado); nunca con dangerouslySetInnerHTML.
 */
const KEY = 'nexvora_chat_v1'
const MAX_MENSAJE = 400
const MAX_HISTORIAL = 38
const FALLO = 'No pude responder en este momento. Intenta de nuevo o escríbenos por WhatsApp.'

function nuevoId() {
  if (globalThis.crypto?.randomUUID) return crypto.randomUUID()
  return Array.from({ length: 4 }, () => Math.random().toString(36).slice(2, 10)).join('')
}

function cargar() {
  try {
    const d = JSON.parse(sessionStorage.getItem(KEY) || 'null')
    if (d && typeof d.sid === 'string' && Array.isArray(d.mensajes)) return d
  } catch {
    /* sessionStorage no disponible o dañado */
  }
  return { sid: nuevoId(), mensajes: [], limite: false }
}

export default function ChatWidget() {
  const { wa, marca } = useSite()
  const [inicial] = useState(cargar)
  const [sid, setSid] = useState(inicial.sid)
  const [mensajes, setMensajes] = useState(inicial.mensajes) // {role, content, bienvenida?}
  const [limite, setLimite] = useState(inicial.limite)
  const [abierto, setAbierto] = useState(false)
  const [texto, setTexto] = useState('')
  const [escribiendo, setEscribiendo] = useState(false)
  const [error, setError] = useState(null) // {mensaje, reintentar: texto|null}
  const fin = useRef(null)
  const campo = useRef(null)
  const burbuja = useRef(null)
  const abortar = useRef(null)
  const whatsapp = wa('Hola, vengo de la web y quiero información.')

  useEffect(() => {
    try {
      sessionStorage.setItem(KEY, JSON.stringify({ sid, mensajes, limite }))
    } catch {
      /* ignorar */
    }
  }, [sid, mensajes, limite])

  // Bienvenida generada por el backend (solo si la conversación está vacía).
  const cargarBienvenida = useCallback(async () => {
    try {
      const r = await fetch('/api/chat/welcome', { headers: { Accept: 'application/json' } })
      if (!r.ok) throw new Error()
      const { mensaje, limite: tope } = await r.json()
      setMensajes((m) => (m.length ? m : [{ role: 'assistant', content: mensaje, bienvenida: true }]))
      if (tope) setLimite(true)
    } catch {
      setMensajes((m) => (m.length ? m : [{ role: 'assistant', content: `¡Hola! Soy el asistente de ${marca}. ¿En qué te puedo ayudar?`, bienvenida: true }]))
    }
  }, [marca])

  useEffect(() => {
    if (abierto && mensajes.length === 0) cargarBienvenida()
  }, [abierto, mensajes.length, cargarBienvenida])

  useEffect(() => {
    if (abierto) fin.current?.scrollIntoView({ block: 'end' })
  }, [mensajes, escribiendo, error, abierto])

  useEffect(() => {
    if (abierto) campo.current?.focus()
  }, [abierto])

  useEffect(() => () => abortar.current?.abort(), [])

  function cerrar() {
    setAbierto(false)
    burbuja.current?.focus()
  }

  async function enviar(contenido, previos) {
    const txt = contenido.trim().slice(0, MAX_MENSAJE)
    if (!txt || escribiendo) return
    setError(null)
    setMensajes([...previos, { role: 'user', content: txt }])
    setEscribiendo(true)
    const ctl = new AbortController()
    abortar.current = ctl
    const historial = previos
      .filter((m) => !m.bienvenida)
      .slice(-MAX_HISTORIAL)
      .map((m) => ({ role: m.role, content: m.content.slice(0, 2000) }))
    try {
      const r = await fetch('/api/chat/message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ session_id: sid, mensaje: txt, historial }),
        signal: ctl.signal,
      })
      if (r.status === 429) {
        setError({ mensaje: 'Enviaste muchos mensajes seguidos. Espera unos minutos o escríbenos por WhatsApp.', reintentar: null })
        return
      }
      if (!r.ok) throw new Error(String(r.status))
      const d = await r.json()
      setMensajes((m) => [...m, { role: 'assistant', content: d.respuesta }])
      if (d.limite) setLimite(true)
    } catch (e) {
      if (e.name === 'AbortError') return
      setError({ mensaje: FALLO, reintentar: txt, previos })
    } finally {
      setEscribiendo(false)
    }
  }

  function onSubmit(e) {
    e.preventDefault()
    if (!texto.trim() || limite) return
    const t = texto
    setTexto('')
    enviar(t, mensajes)
  }

  function reiniciar() {
    abortar.current?.abort()
    setSid(nuevoId())
    setMensajes([])
    setLimite(false)
    setError(null)
    setEscribiendo(false)
    setTexto('')
    campo.current?.focus()
  }

  return (
    <>
      {!abierto && (
        <button
          ref={burbuja}
          type="button"
          onClick={() => setAbierto(true)}
          aria-label="Abrir chat con el asistente"
          aria-haspopup="dialog"
          className="fixed bottom-24 right-5 z-40 flex h-14 items-center gap-2 rounded-full bg-brand px-5 font-semibold text-white shadow-[0_10px_30px_-6px_rgba(37,99,235,0.6)] transition hover:scale-105 hover:bg-brand-dark sm:bottom-[6.5rem] sm:right-6"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-full bg-white" aria-hidden="true">
            <img src="/logo.webp" alt="" width="24" height="24" className="h-6 w-6" />
          </span>
          <span className="hidden sm:inline">Chatea con nosotros</span>
        </button>
      )}

      {abierto && (
        <section
          role="dialog"
          aria-label={`Asistente de ${marca}`}
          onKeyDown={(e) => e.key === 'Escape' && cerrar()}
          className="fixed inset-x-0 bottom-0 z-50 flex h-[min(100dvh,640px)] flex-col overflow-hidden border border-line bg-white shadow-2xl sm:inset-x-auto sm:bottom-6 sm:right-6 sm:w-[390px] sm:rounded-2xl"
        >
          <header className="flex items-center gap-2 bg-navy px-4 py-3 text-white">
            <img src="/logo.webp" alt="" width="32" height="32" className="h-8 w-8 shrink-0" />
            <div className="min-w-0 flex-1">
              <p className="truncate font-bold">Asistente de {marca}</p>
              <p className="text-xs text-white/70">Respuestas automáticas con IA</p>
            </div>
            {whatsapp && (
              <a
                href={whatsapp}
                target="_blank"
                rel="noopener noreferrer"
                aria-label="Escribir por WhatsApp (se abre en una nueva pestaña)"
                className="flex items-center gap-1.5 rounded-full bg-[#1fae53] px-3 py-1.5 text-sm font-semibold hover:bg-[#1a9a49]"
              >
                <WhatsAppIcon className="h-4 w-4" /> WhatsApp
              </a>
            )}
            <button type="button" onClick={reiniciar} aria-label="Reiniciar conversación" title="Reiniciar conversación" className="rounded-full p-2 hover:bg-white/10">
              <RotateCcw className="h-4 w-4" aria-hidden="true" />
            </button>
            <button type="button" onClick={cerrar} aria-label="Cerrar chat" className="rounded-full p-2 hover:bg-white/10">
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
          </header>

          <div role="log" aria-live="polite" aria-label="Conversación" className="flex-1 space-y-3 overflow-y-auto bg-mist px-4 py-4">
            {mensajes.map((m, i) =>
              m.role === 'user' ? (
                <div key={i} className="flex justify-end">
                  <p className="max-w-[85%] whitespace-pre-wrap break-words rounded-2xl rounded-br-md bg-brand px-3.5 py-2 text-[15px] text-white">
                    <span className="sr-only">Tú: </span>
                    {m.content}
                  </p>
                </div>
              ) : (
                <div key={i} className="flex justify-start">
                  <div className="chat-md max-w-[88%] break-words rounded-2xl rounded-bl-md border border-line bg-white px-3.5 py-2 text-navy">
                    <span className="sr-only">Asistente: </span>
                    <Markdown>{m.content}</Markdown>
                  </div>
                </div>
              ),
            )}
            {escribiendo && (
              <div className="flex justify-start" role="status">
                <p className="flex items-center gap-1 rounded-2xl rounded-bl-md border border-line bg-white px-3.5 py-2.5 text-sm text-muted">
                  <span className="sr-only">Escribiendo…</span>
                  <span aria-hidden="true" className="flex gap-1">
                    {[0, 150, 300].map((d) => (
                      <span key={d} className="h-1.5 w-1.5 animate-bounce rounded-full bg-muted" style={{ animationDelay: `${d}ms` }} />
                    ))}
                  </span>
                </p>
              </div>
            )}
            {error && (
              <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-3 text-sm text-red-800">
                <p>{error.mensaje}</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  {error.reintentar && (
                    <button type="button" onClick={() => enviar(error.reintentar, error.previos)} className="rounded-full bg-red-600 px-3 py-1 font-semibold text-white hover:bg-red-700">
                      Reintentar
                    </button>
                  )}
                  {whatsapp && (
                    <a href={whatsapp} target="_blank" rel="noopener noreferrer" className="rounded-full border border-red-300 bg-white px-3 py-1 font-semibold hover:bg-red-100">
                      Escribir por WhatsApp
                    </a>
                  )}
                </div>
              </div>
            )}
            <div ref={fin} />
          </div>

          <form onSubmit={onSubmit} className="border-t border-line bg-white p-3">
            {limite ? (
              <p className="px-1 py-2 text-center text-sm text-muted">
                Esta conversación llegó a su límite.{' '}
                <button type="button" onClick={reiniciar} className="font-semibold text-brand underline">Empezar de nuevo</button>
              </p>
            ) : (
              <div className="flex items-end gap-2">
                <label htmlFor="chat-texto" className="sr-only">Escribe tu mensaje</label>
                <textarea
                  id="chat-texto"
                  ref={campo}
                  value={texto}
                  rows={1}
                  maxLength={MAX_MENSAJE}
                  onChange={(e) => setTexto(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) onSubmit(e)
                  }}
                  placeholder="Escribe tu mensaje…"
                  className="max-h-28 min-h-11 flex-1 resize-none rounded-xl border border-line px-3 py-2.5 text-[15px] focus:border-brand"
                />
                <button
                  type="submit"
                  disabled={!texto.trim() || escribiendo}
                  aria-label="Enviar mensaje"
                  className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-brand text-white transition hover:bg-brand-dark disabled:opacity-40"
                >
                  <Send className="h-5 w-5" aria-hidden="true" />
                </button>
              </div>
            )}
            <p className="mt-2 text-center text-[11px] text-muted">Asistente con IA: los precios son rangos aproximados.</p>
          </form>
        </section>
      )}
    </>
  )
}
