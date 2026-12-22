import { createContext, useContext } from 'react'
import { useApi } from './api.js'
import { whatsappUrl } from './format.js'

const SiteContext = createContext(null)

/** Contenido global del sitio (GET /api/public/site): textos, contacto, fundador, servicios. */
export function SiteProvider({ children }) {
  const state = useApi('/api/public/site')
  return <SiteContext.Provider value={state}>{children}</SiteContext.Provider>
}

export function useSite() {
  const { data, error, loading } = useContext(SiteContext)
  const site = data || { empresa: {}, contacto: {}, horario: {}, textos: {}, fundador: {}, servicios: [] }
  const t = site.textos || {}
  return {
    site,
    t,
    error,
    loading,
    marca: site.empresa?.nombre || 'Nexvora Systems',
    /** Portada o fondo editable desde el panel Imágenes (uso portada_<página> / fondo_<zona>); null si no hay. */
    portada: (uso) => site.portadas?.[uso] || null,
    /** Enlace de WhatsApp con el mensaje por defecto (o uno propio). */
    wa: (mensaje) => whatsappUrl(site.contacto?.whatsapp, mensaje ?? t.whatsapp_mensaje ?? ''),
  }
}
