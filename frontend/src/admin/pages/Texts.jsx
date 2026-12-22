import { useEffect, useMemo, useState } from 'react'
import { get, put } from '../api.js'
import {
  Async, Btn, Field, Input, ListEditor, PageHeader, Textarea, filasALista, filasAParrafos, listaAFilas, parrafosAFilas, useLoad, useUi,
} from '../ui.jsx'

/*
 * Definición de secciones. Tipos de campo:
 *  - text / area: texto simple
 *  - list: filas con columnas (se guarda como "a | b | c" por línea; el usuario no lo ve)
 *  - paras: lista de párrafos (se guarda separado por línea en blanco)
 */
const T = (k, label, extra = {}) => ({ k: `texto_${k}`, label, type: 'text', ...extra })
const A = (k, label, extra = {}) => ({ k: `texto_${k}`, label, type: 'area', ...extra })

const SECCIONES = [
  {
    id: 'hero', titulo: 'Inicio / Hero', campos: [
      T('hero_etiqueta', 'Etiqueta sobre el título'),
      T('hero_titulo', 'Título principal'),
      A('hero_subtitulo', 'Subtítulo', { rows: 4 }),
      T('hero_cta', 'Botón principal'),
      T('hero_cta_secundario', 'Botón secundario'),
      { k: 'texto_hero_puntos', label: 'Puntos destacados', type: 'list', addLabel: 'Agregar punto', cols: [{ label: 'Punto', placeholder: 'Ej. Diagnóstico gratis' }] },
      { k: 'texto_hero_chat', label: 'Conversación de ejemplo (tarjeta del hero)', type: 'list', addLabel: 'Agregar mensaje', cols: [
        { label: 'Quién escribe', type: 'select', options: [['cliente', 'Cliente'], ['asistente', 'Asistente']] },
        { label: 'Mensaje', type: 'textarea' }] },
    ],
  },
  {
    id: 'problemas', titulo: 'Problemas que resolvemos', campos: [
      T('problemas_titulo', 'Título de la sección'),
      A('problemas_subtitulo', 'Subtítulo'),
      { k: 'texto_problemas', label: 'Problemas', type: 'list', addLabel: 'Agregar problema', cols: [
        { label: 'Título', placeholder: 'Ej. Mensajes sin responder' },
        { label: 'El problema', type: 'textarea' },
        { label: 'Cómo lo resolvemos', type: 'textarea' },
        { label: 'Enlace al hacer clic', placeholder: '/servicios/bot-ia  o  /productos#agenda-citas' }] },
    ],
  },
  {
    id: 'servicios', titulo: 'Servicios (textos generales)', campos: [
      T('servicios_titulo', 'Título de la sección'),
      A('servicios_subtitulo', 'Subtítulo'),
      A('servicios_nota', 'Nota bajo los precios'),
      A('servicio_extras_nota', 'Nota de extras (WhatsApp API)'),
      T('servicio_cta_titulo', 'Título del CTA en cada servicio'),
      A('servicio_cta_subtitulo', 'Subtítulo del CTA en cada servicio'),
    ],
  },
  {
    id: 'proceso', titulo: 'Cómo trabajamos', campos: [
      T('proceso_titulo', 'Título de la sección'),
      A('proceso_subtitulo', 'Subtítulo'),
      { k: 'texto_proceso_pasos', label: 'Pasos del proceso', type: 'list', addLabel: 'Agregar paso', cols: [
        { label: 'Título del paso' }, { label: 'Descripción', type: 'textarea' }] },
    ],
  },
  {
    id: 'boticasalud', titulo: 'Producto BoticaSalud', campos: [
      T('vendemas_etiqueta', 'Etiqueta'),
      T('vendemas_titulo', 'Título'),
      A('vendemas_subtitulo', 'Subtítulo', { rows: 4 }),
      T('vendemas_beneficios_titulo', 'Título de beneficios'),
      { k: 'texto_vendemas_beneficios', label: 'Beneficios', type: 'list', addLabel: 'Agregar beneficio', cols: [
        { label: 'Título' }, { label: 'Descripción', type: 'textarea' }] },
      T('vendemas_para_quien', 'Para quién es'),
      T('vendemas_cta', 'Texto del botón'),
    ],
  },
  {
    id: 'productos', titulo: 'Página de Productos', campos: [
      T('productos_titulo', 'Título'),
      A('productos_subtitulo', 'Subtítulo'),
      T('productos_entrada_titulo', 'Título de productos de entrada'),
      A('productos_entrada_subtitulo', 'Subtítulo de productos de entrada'),
      T('productos_completos_titulo', 'Título de productos completos'),
      A('productos_completos_subtitulo', 'Subtítulo de productos completos'),
      T('productos_cta', 'Texto del botón de cada producto'),
      A('productos_nota', 'Nota al pie'),
      T('complementos_titulo', 'Título de complementos'),
      { k: 'texto_complemento_mantenimiento', label: 'Mantenimiento mensual (título | explicación)', type: 'list', addLabel: 'Agregar', cols: [
        { label: 'Título' }, { label: 'Explicación', type: 'textarea' }] },
      { k: 'texto_complemento_asesoria', label: 'Asesoría (título | explicación)', type: 'list', addLabel: 'Agregar', cols: [
        { label: 'Título' }, { label: 'Explicación', type: 'textarea' }] },
      { k: 'empresa_asesoria_precio', label: 'Precio de la asesoría por sesión (S/, solo número)', type: 'text' },
    ],
  },
  {
    id: 'novedades', titulo: 'Novedades y CTA final', campos: [
      T('novedades_titulo', 'Título de Novedades'),
      A('novedades_subtitulo', 'Subtítulo de Novedades'),
      T('cta_titulo', 'Título del CTA final'),
      A('cta_subtitulo', 'Subtítulo del CTA final'),
      T('cta_boton', 'Texto del botón del CTA'),
    ],
  },
  {
    id: 'nosotros', titulo: 'Nosotros', campos: [
      T('nosotros_titulo', 'Título'),
      A('nosotros_intro', 'Introducción', { rows: 4 }),
      T('nosotros_valores_titulo', 'Título de valores'),
      { k: 'texto_nosotros_valores', label: 'Valores', type: 'list', addLabel: 'Agregar valor', cols: [
        { label: 'Título' }, { label: 'Descripción', type: 'textarea' }] },
    ],
  },
  {
    id: 'fundador', titulo: 'Fundador', campos: [
      { k: 'fundador_nombre', label: 'Nombre', type: 'text' },
      { k: 'fundador_cargo', label: 'Cargo', type: 'text' },
      { k: 'fundador_bio', label: 'Resumen corto (también lo usa el bot)', type: 'area', rows: 4 },
      { k: 'fundador_historia', label: 'Historia (un párrafo por bloque)', type: 'paras', addLabel: 'Agregar párrafo' },
      { k: 'fundador_stack', label: 'Tecnologías (separadas por coma)', type: 'text' },
    ],
  },
  {
    id: 'contacto', titulo: 'Contacto y pie de página', campos: [
      T('contacto_titulo', 'Título de Contacto'),
      A('contacto_subtitulo', 'Subtítulo de Contacto'),
      A('whatsapp_mensaje', 'Mensaje por defecto de WhatsApp'),
      A('footer', 'Texto del pie de página'),
    ],
  },
  {
    id: 'seo', titulo: 'SEO (Google y redes)', campos: [
      T('seo_titulo_inicio', 'Título de Inicio'),
      A('seo_inicio', 'Descripción de Inicio'),
      A('seo_servicios', 'Descripción de Servicios'),
      T('seo_titulo_boticasalud', 'Título de BoticaSalud'),
      T('seo_titulo_productos', 'Título de Productos'),
      A('seo_productos', 'Descripción de Productos'),
      A('seo_boticasalud', 'Descripción de BoticaSalud'),
      A('seo_nosotros', 'Descripción de Nosotros'),
      A('seo_novedades', 'Descripción de Novedades'),
      A('seo_contacto', 'Descripción de Contacto'),
    ],
  },
]

// Estado del formulario: listas como filas, el resto como texto.
function aEstado(seccion, valores) {
  const e = {}
  for (const c of seccion.campos) {
    const v = valores[c.k] ?? ''
    e[c.k] = c.type === 'list' ? listaAFilas(v, c.cols.length) : c.type === 'paras' ? parrafosAFilas(v) : v
  }
  return e
}
function aValores(seccion, estado) {
  const out = {}
  for (const c of seccion.campos) {
    const v = estado[c.k]
    out[c.k] = c.type === 'list' ? filasALista(v) : c.type === 'paras' ? filasAParrafos(v) : v
  }
  return out
}

function Formulario({ seccion, valores, onSaved }) {
  const ui = useUi()
  const inicial = useMemo(() => aEstado(seccion, valores), [seccion, valores])
  const [est, setEst] = useState(inicial)
  const [guardando, setGuardando] = useState(false)
  useEffect(() => setEst(inicial), [inicial])
  const cambiado = JSON.stringify(est) !== JSON.stringify(inicial)

  async function guardar() {
    setGuardando(true)
    try {
      await put('/api/admin/settings', { valores: aValores(seccion, est) })
      ui.ok('Cambios guardados. Ya se ven en la web.')
      onSaved()
    } catch (e) {
      ui.err(e)
    } finally {
      setGuardando(false)
    }
  }
  const set = (k) => (v) => setEst((s) => ({ ...s, [k]: v }))

  return (
    <div className="card space-y-5 p-5 sm:p-6">
      {seccion.campos.map((c) => (
        <div key={c.k}>
          {c.type === 'text' && <Field label={c.label}><Input value={est[c.k]} onChange={(e) => set(c.k)(e.target.value)} /></Field>}
          {c.type === 'area' && <Field label={c.label}><Textarea rows={c.rows || 3} value={est[c.k]} onChange={(e) => set(c.k)(e.target.value)} /></Field>}
          {c.type === 'list' && (
            <fieldset>
              <legend className="mb-2 text-sm font-semibold">{c.label}</legend>
              <ListEditor columns={c.cols} rows={est[c.k]} onChange={set(c.k)} addLabel={c.addLabel} />
            </fieldset>
          )}
          {c.type === 'paras' && (
            <fieldset>
              <legend className="mb-2 text-sm font-semibold">{c.label}</legend>
              <ListEditor columns={[{ label: 'Párrafo', type: 'textarea', rows: 4 }]} rows={est[c.k]} onChange={set(c.k)} addLabel={c.addLabel} />
            </fieldset>
          )}
        </div>
      ))}
      <div className="sticky bottom-3 flex items-center justify-end gap-3 rounded-2xl bg-white/90 py-2 backdrop-blur">
        {cambiado && <span className="text-sm font-medium text-amber-700">Cambios sin guardar</span>}
        <Btn onClick={guardar} loading={guardando} disabled={!cambiado}>Guardar</Btn>
      </div>
    </div>
  )
}

export default function Texts() {
  const [sec, setSec] = useState(SECCIONES[0].id)
  const st = useLoad(async () => Object.fromEntries((await get('/api/admin/settings')).map((s) => [s.clave, s.valor])))
  const seccion = SECCIONES.find((s) => s.id === sec)
  return (
    <>
      <PageHeader title="Textos de la web" subtitle="Edita lo que dice tu página. Se publica apenas guardas." />
      <div className="mb-5 flex gap-2 overflow-x-auto pb-2" role="tablist" aria-label="Secciones">
        {SECCIONES.map((s) => (
          <button key={s.id} type="button" role="tab" aria-selected={sec === s.id} onClick={() => setSec(s.id)}
            className={`shrink-0 rounded-full border px-4 py-2 text-sm font-semibold transition ${sec === s.id ? 'border-brand bg-brand text-white' : 'border-line bg-white hover:bg-mist'}`}>
            {s.titulo}
          </button>
        ))}
      </div>
      <Async state={st}>{(valores) => <Formulario key={sec} seccion={seccion} valores={valores} onSaved={st.reload} />}</Async>
    </>
  )
}
