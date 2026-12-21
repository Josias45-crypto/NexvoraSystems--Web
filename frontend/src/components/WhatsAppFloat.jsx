import WhatsAppIcon from './WhatsAppIcon.jsx'
import { useSite } from '../lib/site.jsx'

export default function WhatsAppFloat() {
  const { wa } = useSite()
  const href = wa()
  if (!href) return null
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      aria-label="Escríbenos por WhatsApp (se abre en una nueva pestaña)"
      className="group fixed bottom-5 right-5 z-40 flex h-14 w-14 items-center justify-center rounded-full bg-[#1fae53] text-white shadow-[0_10px_30px_-6px_rgba(31,174,83,0.6)] transition hover:scale-105 hover:bg-[#1a9a49] sm:bottom-6 sm:right-6"
    >
      <WhatsAppIcon className="relative h-7 w-7" />
    </a>
  )
}
