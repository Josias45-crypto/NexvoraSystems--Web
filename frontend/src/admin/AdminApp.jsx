import { createContext, useContext, useEffect, useState } from 'react'
import { Navigate, NavLink, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import {
  Bot, CalendarCheck, FileText, Home, Image as ImageIcon, LogOut, Menu, Newspaper, Package, Settings, ShoppingBag, SlidersHorizontal, X,
} from 'lucide-react'
import { api, get, post, sesionExpirada } from './api.js'
import { Loading, UiProvider } from './ui.jsx'
import Login from './pages/Login.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Appointments from './pages/Appointments.jsx'
import Texts from './pages/Texts.jsx'
import ServicesAdmin from './pages/ServicesAdmin.jsx'
import ProductsAdmin from './pages/ProductsAdmin.jsx'
import ExtrasComplexity from './pages/ExtrasComplexity.jsx'
import BotAdmin from './pages/BotAdmin.jsx'
import Posts from './pages/Posts.jsx'
import MediaAdmin from './pages/MediaAdmin.jsx'
import SettingsAdmin from './pages/SettingsAdmin.jsx'

const AuthCtx = createContext(null)
export const useAuth = () => useContext(AuthCtx)

function AuthProvider({ children }) {
  const [user, setUser] = useState(undefined) // undefined = comprobando
  const [aviso, setAviso] = useState('')

  useEffect(() => {
    get('/api/auth/me').then((r) => setUser(r.usuario)).catch(() => setUser(null))
    const onExp = () => {
      setUser((u) => {
        if (u) setAviso('Tu sesión expiró. Inicia sesión de nuevo.')
        return null
      })
    }
    sesionExpirada.addEventListener('expirada', onExp)
    return () => sesionExpirada.removeEventListener('expirada', onExp)
  }, [])

  const login = async (usuario, password) => {
    const r = await post('/api/auth/login', { usuario, password })
    setAviso('')
    setUser(r.usuario)
  }
  const logout = async () => {
    await api('/api/auth/logout', { method: 'POST' }).catch(() => {})
    setUser(null)
  }
  return <AuthCtx.Provider value={{ user, aviso, login, logout }}>{children}</AuthCtx.Provider>
}

const NAV = [
  ['/admin', 'Inicio', Home, true],
  ['/admin/citas', 'Citas', CalendarCheck],
  ['/admin/textos', 'Textos de la web', FileText],
  ['/admin/servicios', 'Servicios', Package],
  ['/admin/productos', 'Productos', ShoppingBag],
  ['/admin/extras', 'Extras y complejidad', SlidersHorizontal],
  ['/admin/bot', 'Bot', Bot],
  ['/admin/novedades', 'Novedades', Newspaper],
  ['/admin/imagenes', 'Imágenes', ImageIcon],
  ['/admin/ajustes', 'Ajustes', Settings],
]

function Shell() {
  const { user, logout } = useAuth()
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  useEffect(() => setOpen(false), [pathname])
  if (user === undefined) return <Loading />
  if (!user) return <Navigate to="/admin/login" replace state={{ from: pathname }} />

  const link = ({ isActive }) =>
    `flex items-center gap-3 rounded-xl px-3.5 py-3 text-[15px] font-semibold transition ${
      isActive ? 'bg-brand text-white shadow' : 'text-navy/80 hover:bg-mist'
    }`
  const nav = (
    <nav aria-label="Panel" className="flex flex-col gap-1">
      {NAV.map(([to, label, Icon, end]) => (
        <NavLink key={to} to={to} end={end} className={link}>
          <Icon className="h-5 w-5" aria-hidden="true" /> {label}
        </NavLink>
      ))}
      <button type="button" onClick={logout} className="mt-3 flex items-center gap-3 rounded-xl px-3.5 py-3 text-[15px] font-semibold text-red-600 hover:bg-red-50">
        <LogOut className="h-5 w-5" aria-hidden="true" /> Cerrar sesión
      </button>
    </nav>
  )
  return (
    <div className="min-h-dvh bg-mist lg:grid lg:grid-cols-[260px_1fr]">
      <aside className="sticky top-0 hidden h-dvh overflow-y-auto border-r border-line bg-white p-4 lg:block">
        <div className="mb-6 flex items-center gap-2.5 px-2 pt-2">
          <img src="/logo-96.png" alt="" className="h-9 w-9 rounded-lg" />
          <div>
            <p className="text-[15px] font-extrabold leading-tight">Nexvora Systems</p>
            <p className="text-xs text-muted">Panel · {user}</p>
          </div>
        </div>
        {nav}
      </aside>

      <header className="sticky top-0 z-40 flex h-14 items-center justify-between border-b border-line bg-white/95 px-4 backdrop-blur lg:hidden">
        <div className="flex items-center gap-2">
          <img src="/logo-96.png" alt="" className="h-8 w-8 rounded-lg" />
          <span className="font-extrabold">Panel</span>
        </div>
        <button type="button" aria-label={open ? 'Cerrar menú' : 'Abrir menú'} aria-expanded={open} onClick={() => setOpen((v) => !v)} className="rounded-xl p-2.5 hover:bg-mist">
          {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </header>
      {open && (
        <div className="fixed inset-x-0 bottom-0 top-14 z-30 overflow-y-auto bg-white p-4 lg:hidden">{nav}</div>
      )}

      <main className="min-w-0 p-4 sm:p-6 lg:p-8">
        <div className="mx-auto max-w-5xl">
          <Outlet />
        </div>
      </main>
    </div>
  )
}

export default function AdminApp() {
  // El panel no se indexa (además del encabezado X-Robots-Tag del backend y su exclusión del sitemap).
  useEffect(() => {
    const prev = document.title
    document.title = 'Panel | Nexvora Systems'
    const meta = document.createElement('meta')
    meta.name = 'robots'
    meta.content = 'noindex, nofollow'
    document.head.appendChild(meta)
    return () => {
      meta.remove()
      document.title = prev
    }
  }, [])

  return (
    <UiProvider>
      <AuthProvider>
        <Routes>
          <Route path="login" element={<Login />} />
          <Route element={<Shell />}>
            <Route index element={<Dashboard />} />
            <Route path="citas" element={<Appointments />} />
            <Route path="textos" element={<Texts />} />
            <Route path="servicios" element={<ServicesAdmin />} />
            <Route path="productos" element={<ProductsAdmin />} />
            <Route path="extras" element={<ExtrasComplexity />} />
            <Route path="bot" element={<BotAdmin />} />
            <Route path="novedades" element={<Posts />} />
            <Route path="imagenes" element={<MediaAdmin />} />
            <Route path="ajustes" element={<SettingsAdmin />} />
            <Route path="*" element={<Navigate to="/admin" replace />} />
          </Route>
        </Routes>
      </AuthProvider>
    </UiProvider>
  )
}
