import { useState } from 'react'
import { Copy, ImageIcon, Trash2, Upload, UserRound } from 'lucide-react'
import { api, del, get, patch } from '../api.js'
import { slugify } from '../../lib/format.js'
import { Async, Badge, Btn, Field, Input, PageHeader, useLoad, useUi } from '../ui.jsx'

export async function subirImagen(file, uso) {
  const form = new FormData()
  form.append('archivo', file)
  form.append('uso', uso)
  return api('/api/admin/media/upload', { method: 'POST', form })
}

const PORTADAS = [
  ['portada_inicio', 'Inicio', 'Banner principal; todas las portadas rotan en carrusel'],
  ['portada_nosotros', 'Nosotros', 'Franja del título'],
  ['portada_contacto', 'Contacto', 'Franja del título'],
  ['portada_novedades', 'Novedades', 'Franja del título de la lista'],
  ['portada_productos', 'Productos', 'Franja del título'],
  ['portada_servicio', 'Detalle de servicio', 'Franja del título de cada servicio'],
  ['portada_articulo', 'Detalle de novedad', 'Franja del título de cada artículo'],
  ['fondo_cta', 'Bloque final “Agenda tu diagnóstico”', 'Fondo (se ve en casi todas las páginas)'],
]

function Ranura({ uso, titulo, nota, media, subiendo, onSubir, onQuitar }) {
  const actual = media.filter((m) => m.uso === uso).sort((a, b) => b.id - a.id)[0]
  return (
    <li className="card flex gap-3 p-3">
      {actual ? <img src={actual.url} alt="" loading="lazy" className="h-16 w-24 shrink-0 rounded-lg border border-line object-cover" /> :
        <span className="flex h-16 w-24 shrink-0 items-center justify-center rounded-lg bg-mist text-muted"><ImageIcon className="h-5 w-5" /></span>}
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-bold">{titulo}</p>
        <p className="truncate text-xs text-muted">{nota} · <code>{uso}</code></p>
        <div className="mt-1.5 flex gap-1.5">
          <label className="btn btn-secondary min-h-9 cursor-pointer px-2.5 py-1 text-xs">
            <Upload className="h-3.5 w-3.5" /> {actual ? 'Cambiar' : 'Subir'}
            <input type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" disabled={subiendo} onChange={(e) => onSubir(e, uso)} />
          </label>
          {actual && <Btn variant="danger" className="min-h-9 px-2 py-1 text-xs" aria-label={`Quitar imagen de ${titulo}`} onClick={() => onQuitar(actual)}><Trash2 className="h-3.5 w-3.5" /></Btn>}
        </div>
      </div>
    </li>
  )
}

export default function MediaAdmin() {
  const ui = useUi()
  const st = useLoad(() => get('/api/admin/media'))
  const sitio = useLoad(() => get('/api/public/site'))
  const [uso, setUso] = useState('')
  const [subiendo, setSubiendo] = useState(false)

  async function subir(e, usoFinal, avisoReemplazo) {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    setSubiendo(true)
    try {
      await subirImagen(file, usoFinal)
      if (avisoReemplazo) {
        // La foto de perfil vigente es la última: se borran las anteriores para no acumular.
        const previas = st.data.filter((m) => m.uso === usoFinal)
        await Promise.all(previas.map((m) => del(`/api/admin/media/${m.id}`)))
      }
      ui.ok('Imagen subida')
      st.reload()
    } catch (err) { ui.err(err) } finally { setSubiendo(false) }
  }
  async function borrar(m) {
    if (!(await ui.confirm('La imagen se eliminará. Si se usa en una novedad o servicio, dejará de mostrarse.'))) return
    try { await del(`/api/admin/media/${m.id}`); ui.ok('Imagen eliminada'); st.reload() } catch (err) { ui.err(err) }
  }
  async function copiar(texto) {
    try { await navigator.clipboard.writeText(texto); ui.ok('Copiado') } catch { ui.err(new Error('No se pudo copiar')) }
  }
  async function cambiarUso(m) {
    const nuevo = window.prompt('Uso de la imagen (minúsculas, números, _ y -)', m.uso)
    if (nuevo === null) return
    try { await patch(`/api/admin/media/${m.id}`, { uso: nuevo.trim() }); ui.ok('Uso actualizado'); st.reload() } catch (err) { ui.err(err) }
  }

  const problemas = (sitio.data?.textos?.problemas || '').split('\n').map((l) => l.split('|')[0].trim()).filter(Boolean)
  const accept = 'image/png,image/jpeg,image/webp,image/gif'
  return (
    <>
      <PageHeader title="Imágenes" subtitle="Galería, foto del fundador e imágenes de servicios y novedades" />
      <Async state={st}>
        {(media) => {
          const foto = media.filter((m) => m.uso === 'foto_perfil').sort((a, b) => b.id - a.id)[0]
          return (
            <div className="space-y-8">
              <section className="card flex flex-col items-center gap-5 p-5 sm:flex-row">
                {foto ? <img src={foto.url} alt="Foto de perfil actual" className="h-28 w-28 rounded-2xl object-cover" /> :
                  <span className="flex h-28 w-28 items-center justify-center rounded-2xl bg-mist text-muted"><UserRound className="h-10 w-10" /></span>}
                <div className="text-center sm:text-left">
                  <h2 className="text-lg font-bold">Foto de perfil del fundador</h2>
                  <p className="mt-1 text-sm text-muted">Aparece en “Nosotros”. Al subir una nueva se reemplaza la anterior.</p>
                  <label className="btn btn-primary mt-3 min-h-11 cursor-pointer px-4 py-2.5">
                    <Upload className="h-4 w-4" /> {subiendo ? 'Subiendo…' : foto ? 'Cambiar foto' : 'Subir foto'}
                    <input type="file" accept={accept} className="sr-only" disabled={subiendo} onChange={(e) => subir(e, 'foto_perfil', true)} />
                  </label>
                </div>
              </section>

              <section>
                <h2 className="text-lg font-bold">Portadas y fondos de la web</h2>
                <p className="mb-3 mt-1 text-sm text-muted">Una imagen por ranura; al subir otra se reemplaza la anterior. Mejor horizontal, ~2100 px de ancho, suave y sin texto (la web le pone un degradado encima). Sin imagen, la franja se ve como siempre. Los cambios se ven al reconstruir el sitio (Ajustes).</p>
                <ul className="grid gap-3 sm:grid-cols-2">
                  {PORTADAS.map(([uso, titulo, nota]) => (
                    <Ranura key={uso} uso={uso} titulo={titulo} nota={nota} media={media} subiendo={subiendo} onSubir={(e, u) => subir(e, u, true)} onQuitar={borrar} />
                  ))}
                </ul>
              </section>

              {problemas.length > 0 && (
                <section>
                  <h2 className="text-lg font-bold">Imágenes de “¿Te suena familiar?”</h2>
                  <p className="mb-3 mt-1 text-sm text-muted">Una por tarjeta de problema (arriba de la tarjeta). Si cambias el título de un problema en Textos, la ranura cambia de nombre.</p>
                  <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {problemas.map((titulo) => (
                      <Ranura key={titulo} uso={`problema_${slugify(titulo)}`} titulo={titulo} nota="Tarjeta" media={media} subiendo={subiendo} onSubir={(e, u) => subir(e, u, true)} onQuitar={borrar} />
                    ))}
                  </ul>
                </section>
              )}

              <section className="card space-y-3 p-5">
                <h2 className="text-lg font-bold">Subir imagen a la galería</h2>
                <div className="grid gap-3 sm:grid-cols-[1fr_auto] sm:items-end">
                  <Field label="Uso (opcional)" hint="Ej. servicio_bot-ia, novedad. Solo minúsculas, números, _ y -."><Input value={uso} onChange={(e) => setUso(e.target.value.toLowerCase())} maxLength={100} /></Field>
                  <label className="btn btn-secondary min-h-11 cursor-pointer px-4 py-2.5">
                    <Upload className="h-4 w-4" /> Elegir archivo
                    <input type="file" accept={accept} className="sr-only" disabled={subiendo} onChange={(e) => subir(e, uso.trim(), false)} />
                  </label>
                </div>
                <p className="text-xs text-muted">PNG, JPG, WEBP o GIF · máx. 5 MB.</p>
              </section>

              <section>
                <h2 className="mb-3 text-lg font-bold">Galería ({media.length})</h2>
                {media.length === 0 ? <p className="card p-6 text-center text-muted">Aún no hay imágenes.</p> : (
                  <ul className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
                    {media.map((m) => (
                      <li key={m.id} className="card overflow-hidden">
                        <img src={m.url} alt="" loading="lazy" className="aspect-video w-full bg-mist object-cover" />
                        <div className="space-y-2 p-3">
                          <button type="button" onClick={() => cambiarUso(m)} className="text-left" title="Cambiar uso">
                            {m.uso ? <Badge tone="blue">{m.uso}</Badge> : <Badge>sin uso</Badge>}
                          </button>
                          <div className="flex gap-1">
                            <Btn variant="secondary" className="min-h-9 flex-1 px-2 py-1.5 text-xs" onClick={() => copiar(m.uso || m.url)}><Copy className="h-3.5 w-3.5" /> {m.uso ? 'Copiar uso' : 'Copiar URL'}</Btn>
                            <Btn variant="danger" className="min-h-9 px-2.5 py-1.5" aria-label="Eliminar" onClick={() => borrar(m)}><Trash2 className="h-4 w-4" /></Btn>
                          </div>
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            </div>
          )
        }}
      </Async>
    </>
  )
}
