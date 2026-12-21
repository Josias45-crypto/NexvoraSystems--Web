import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { Menu, X, CalendarCheck } from 'lucide-react'
import Logo from './Logo.jsx'

export const NAV = [
  { to: '/servicios', label: 'Servicios' },
  { to: '/productos/vendemas', label: 'VendeMas' },
  { to: '/nosotros', label: 'Nosotros' },
  { to: '/novedades', label: 'Novedades' },
  { to: '/contacto', label: 'Contacto' },
]

export default function Header() {
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const { pathname } = useLocation()

  useEffect(() => setOpen(false), [pathname])

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    if (!open) return
    const onKey = (e) => e.key === 'Escape' && setOpen(false)
    document.addEventListener('keydown', onKey)
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', onKey)
      document.body.style.overflow = ''
    }
  }, [open])

  const linkClass = ({ isActive }) =>
    `rounded-lg px-3 py-2 text-[15px] font-medium transition ${
      isActive ? 'text-brand' : 'text-navy/75 hover:text-navy hover:bg-mist'
    }`

  return (
    <header
      className={`sticky top-0 z-40 border-b transition duration-300 ${
        scrolled || open ? 'border-line bg-white/90 backdrop-blur-lg' : 'border-transparent bg-white/60 backdrop-blur'
      }`}
    >
      <div className="container-nx flex h-16 items-center justify-between gap-4 lg:h-[72px]">
        <Logo />
        <nav aria-label="Principal" className="hidden items-center gap-1 lg:flex">
          {NAV.map((n) => (
            <NavLink key={n.to} to={n.to} className={linkClass}>
              {n.label}
            </NavLink>
          ))}
        </nav>
        <div className="flex items-center gap-2">
          <Link to="/contacto" className="btn btn-primary hidden min-h-10 px-4 py-2 text-sm sm:inline-flex">
            <CalendarCheck className="h-4 w-4" aria-hidden="true" />
            Diagnóstico gratis
          </Link>
          <button
            type="button"
            className="inline-flex h-11 w-11 items-center justify-center rounded-xl text-navy hover:bg-mist lg:hidden"
            aria-expanded={open}
            aria-controls="menu-movil"
            aria-label={open ? 'Cerrar menú' : 'Abrir menú'}
            onClick={() => setOpen((v) => !v)}
          >
            {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
          </button>
        </div>
      </div>

      {open && (
        <nav id="menu-movil" aria-label="Menú móvil" className="border-t border-line bg-white lg:hidden">
          <div className="container-nx flex h-[calc(100dvh-4rem)] flex-col gap-1 overflow-y-auto py-4">
            {NAV.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                className={({ isActive }) =>
                  `rounded-xl px-4 py-3.5 text-lg font-semibold ${isActive ? 'bg-blue-50 text-brand' : 'text-navy hover:bg-mist'}`
                }
              >
                {n.label}
              </NavLink>
            ))}
            <Link to="/contacto" className="btn btn-primary mt-4">
              <CalendarCheck className="h-5 w-5" aria-hidden="true" />
              Agenda tu diagnóstico gratis
            </Link>
          </div>
        </nav>
      )}
    </header>
  )
}
