import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout.jsx'
import { SiteProvider } from './lib/site.jsx'
import Home from './pages/Home.jsx'
import Services from './pages/Services.jsx'
import ServiceDetail from './pages/ServiceDetail.jsx'
import BoticaSalud from './pages/BoticaSalud.jsx'
import Products from './pages/Products.jsx'
import About from './pages/About.jsx'
import News from './pages/News.jsx'
import NewsDetail from './pages/NewsDetail.jsx'
import Contact from './pages/Contact.jsx'
import NotFound from './pages/NotFound.jsx'

// El panel se carga bajo demanda: no pesa en la web pública.
const AdminApp = lazy(() => import('./admin/AdminApp.jsx'))

function PublicSite() {
  return (
    <SiteProvider>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="servicios" element={<Services />} />
          <Route path="servicios/:slug" element={<ServiceDetail />} />
          <Route path="productos" element={<Products />} />
          <Route path="productos/boticasalud" element={<BoticaSalud />} />
          <Route path="productos/vendemas" element={<Navigate to="/productos/boticasalud" replace />} />
          <Route path="servicios/vendemas" element={<Navigate to="/productos/boticasalud" replace />} />
          <Route path="nosotros" element={<About />} />
          <Route path="novedades" element={<News />} />
          <Route path="novedades/:slug" element={<NewsDetail />} />
          <Route path="contacto" element={<Contact />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </SiteProvider>
  )
}

export default function App() {
  return (
    <Routes>
      <Route
        path="admin/*"
        element={
          <Suspense fallback={<div className="p-10 text-center text-muted">Cargando panel…</div>}>
            <AdminApp />
          </Suspense>
        }
      />
      <Route path="*" element={<PublicSite />} />
    </Routes>
  )
}
