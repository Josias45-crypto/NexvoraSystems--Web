import { StrictMode } from 'react'
import { createRoot, hydrateRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import '@fontsource-variable/plus-jakarta-sans'
import './index.css'
import App from './App.jsx'
import { cargarPrecarga } from './lib/api.js'
import { normalizarRuta } from './lib/siteUrl.js'

const raiz = document.getElementById('root')
const app = (
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>
)

// Si el HTML viene pre-renderizado para esta misma ruta, se "hidrata"; si no (ruta nueva, /admin, 404), se monta normal.
if (raiz.hasChildNodes() && raiz.dataset.prerender === normalizarRuta(window.location.pathname)) {
  cargarPrecarga()
  hydrateRoot(raiz, app)
} else {
  raiz.textContent = ''
  createRoot(raiz).render(app)
}
