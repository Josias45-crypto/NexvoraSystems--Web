import { useState } from 'react'
import { Copy, Trash2, Upload, UserRound } from 'lucide-react'
import { api, del, get, patch } from '../api.js'
import { Async, Badge, Btn, Field, Input, PageHeader, useLoad, useUi } from '../ui.jsx'

export async function subirImagen(file, uso) {
  const form = new FormData()
  form.append('archivo', file)
  form.append('uso', uso)
  return api('/api/admin/media/upload', { method: 'POST', form })
}

export default function MediaAdmin() {
  const ui = useUi()
  const st = useLoad(() => get('/api/admin/media'))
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
