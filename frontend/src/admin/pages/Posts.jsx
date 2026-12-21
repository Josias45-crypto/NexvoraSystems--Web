import { useState } from 'react'
import { ArrowLeft, Eye, EyeOff, Image as ImageIcon, Plus, Trash2, Upload, X } from 'lucide-react'
import { del, get, patch, post } from '../api.js'
import Markdown from '../../components/Markdown.jsx'
import { Async, Badge, Btn, Field, Input, Modal, PageHeader, Textarea, Toggle, fechaHora, slugify, useLoad, useUi } from '../ui.jsx'
import { subirImagen } from './MediaAdmin.jsx'

const aLocal = (iso) => (iso ? iso.slice(0, 16) : '')

function SelectorImagen({ media, valor, onChange, onUploaded }) {
  const ui = useUi()
  const [abierto, setAbierto] = useState(false)
  const [subiendo, setSubiendo] = useState(false)
  const actual = media.find((m) => m.id === valor)
  async function subir(e) {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    setSubiendo(true)
    try { const m = await subirImagen(file, 'novedad'); await onUploaded(); onChange(m.id); setAbierto(false); ui.ok('Imagen subida') } catch (err) { ui.err(err) } finally { setSubiendo(false) }
  }
  return (
    <div>
      <p className="mb-1.5 text-sm font-semibold">Imagen de portada</p>
      {actual ? (
        <div className="flex items-center gap-3">
          <img src={actual.url} alt="" className="h-20 w-32 rounded-xl border border-line object-cover" />
          <Btn variant="secondary" onClick={() => setAbierto(true)}>Cambiar</Btn>
          <Btn variant="ghost" onClick={() => onChange(null)}><X className="h-4 w-4" /> Quitar</Btn>
        </div>
      ) : <Btn variant="secondary" onClick={() => setAbierto(true)}><ImageIcon className="h-4 w-4" /> Elegir imagen</Btn>}
      {abierto && (
        <Modal title="Elegir imagen" onClose={() => setAbierto(false)} wide>
          <label className="btn btn-primary mb-4 min-h-11 cursor-pointer px-4 py-2.5">
            <Upload className="h-4 w-4" /> {subiendo ? 'Subiendo…' : 'Subir nueva'}
            <input type="file" accept="image/png,image/jpeg,image/webp,image/gif" className="sr-only" onChange={subir} disabled={subiendo} />
          </label>
          <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            {media.map((m) => (
              <li key={m.id}>
                <button type="button" onClick={() => { onChange(m.id); setAbierto(false) }} className={`block w-full overflow-hidden rounded-xl border-2 ${m.id === valor ? 'border-brand' : 'border-line hover:border-brand/50'}`}>
                  <img src={m.url} alt={m.uso || 'imagen'} loading="lazy" className="aspect-video w-full object-cover" />
                </button>
              </li>
            ))}
          </ul>
        </Modal>
      )}
    </div>
  )
}

function Editor({ post: p, media, onBack, onSaved, reloadMedia }) {
  const ui = useUi()
  const nuevo = !p.id
  const [f, setF] = useState({ ...p, fecha: aLocal(p.fecha) })
  const [slugManual, setSlugManual] = useState(!nuevo)
  const [vista, setVista] = useState('editar') // móvil: editar | vista
  const [g, setG] = useState(false)
  const set = (k, v) => setF((x) => ({ ...x, [k]: v }))

  async function guardar(publicado = f.publicado) {
    setG(true)
    const body = {
      titulo: f.titulo.trim(), slug: f.slug.trim(), resumen: f.resumen, contenido: f.contenido, imagen_id: f.imagen_id ?? null,
      etiqueta: f.etiqueta.trim(), publicado, fecha: f.fecha ? `${f.fecha}:00` : null,
    }
    try {
      const r = nuevo ? await post('/api/admin/posts', body) : await patch(`/api/admin/posts/${p.id}`, body)
      ui.ok(publicado ? 'Novedad guardada y publicada' : 'Novedad guardada como borrador')
      onSaved(r)
    } catch (e) { ui.err(e) } finally { setG(false) }
  }
  async function borrar() {
    if (!(await ui.confirm(`Se eliminará la novedad "${p.titulo}".`))) return
    try { await del(`/api/admin/posts/${p.id}`); ui.ok('Novedad eliminada'); onBack(true) } catch (e) { ui.err(e) }
  }
  const imagen = media.find((m) => m.id === f.imagen_id)

  return (
    <>
      <button type="button" onClick={() => onBack(false)} className="mb-4 inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-brand"><ArrowLeft className="h-4 w-4" /> Todas las novedades</button>
      <PageHeader title={nuevo ? 'Nueva novedad' : 'Editar novedad'}>
        {!nuevo && <Btn variant="danger" onClick={borrar}><Trash2 className="h-4 w-4" /> Eliminar</Btn>}
      </PageHeader>
      <div className="space-y-5">
        <div className="card space-y-4 p-5">
          <Field label="Título"><Input value={f.titulo} maxLength={200} onChange={(e) => { set('titulo', e.target.value); if (!slugManual) set('slug', slugify(e.target.value).slice(0, 200)) }} /></Field>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Dirección web (slug)"><Input value={f.slug} maxLength={200} onChange={(e) => { setSlugManual(true); set('slug', e.target.value) }} /></Field>
            <Field label="Etiqueta" hint="Ej. Anuncio, Guía"><Input value={f.etiqueta} maxLength={60} onChange={(e) => set('etiqueta', e.target.value)} /></Field>
          </div>
          <Field label="Resumen" hint="Aparece en las tarjetas y en Google (máx. 600)."><Textarea rows={3} maxLength={600} value={f.resumen} onChange={(e) => set('resumen', e.target.value)} /></Field>
          <SelectorImagen media={media} valor={f.imagen_id} onChange={(v) => set('imagen_id', v)} onUploaded={reloadMedia} />
          <Field label="Fecha de publicación" hint="Vacío = ahora."><Input type="datetime-local" value={f.fecha} onChange={(e) => set('fecha', e.target.value)} /></Field>
        </div>

        <div>
          <div className="mb-2 flex items-center justify-between">
            <h2 className="text-sm font-semibold">Contenido (Markdown)</h2>
            <div className="inline-flex rounded-full border border-line bg-white p-0.5 lg:hidden" role="tablist">
              {[['editar', 'Editar'], ['vista', 'Vista previa']].map(([id, l]) => (
                <button key={id} type="button" role="tab" aria-selected={vista === id} onClick={() => setVista(id)} className={`rounded-full px-3 py-1.5 text-xs font-semibold ${vista === id ? 'bg-brand text-white' : ''}`}>{l}</button>
              ))}
            </div>
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className={vista === 'vista' ? 'hidden lg:block' : ''}>
              <Textarea rows={22} maxLength={100000} value={f.contenido} onChange={(e) => set('contenido', e.target.value)} className="input font-mono text-sm" placeholder={'## Subtítulo\n\nTexto con **negrita**, [enlaces](https://…) y listas:\n\n- Punto 1\n- Punto 2'} />
              <p className="mt-1 text-xs text-muted">Usa ## para subtítulos, **negrita**, - para listas. El HTML no se interpreta.</p>
            </div>
            <div className={`card min-h-[20rem] overflow-auto p-5 ${vista === 'editar' ? 'hidden lg:block' : ''}`} aria-label="Vista previa">
              {imagen && <img src={imagen.url} alt="" className="mb-4 w-full rounded-xl border border-line" />}
              <h3 className="mb-3 text-2xl font-extrabold">{f.titulo || 'Título de la novedad'}</h3>
              <div className="prose-nx"><Markdown>{f.contenido || '*Aquí verás cómo se ve tu texto…*'}</Markdown></div>
            </div>
          </div>
        </div>

        <div className="card flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
          <Toggle label={f.publicado ? 'Publicada' : 'Borrador'} hint={f.publicado ? 'Visible en la web' : 'No se ve en la web'} checked={f.publicado} onChange={(v) => set('publicado', v)} />
          <div className="flex flex-wrap gap-2">
            <Btn variant="secondary" onClick={() => guardar(false)} loading={g} disabled={!f.titulo.trim() || !f.slug.trim()}>Guardar borrador</Btn>
            <Btn onClick={() => guardar(true)} loading={g} disabled={!f.titulo.trim() || !f.slug.trim()}>Guardar y publicar</Btn>
            {f.publicado && !nuevo && <Btn variant="secondary" onClick={() => guardar(f.publicado)} loading={g}>Guardar cambios</Btn>}
          </div>
        </div>
      </div>
    </>
  )
}

export default function Posts() {
  const ui = useUi()
  const [editando, setEditando] = useState(null)
  const st = useLoad(async () => {
    const [posts, media] = await Promise.all([get('/api/admin/posts'), get('/api/admin/media')])
    return { posts, media }
  })
  async function alternar(p) {
    try { await patch(`/api/admin/posts/${p.id}`, { publicado: !p.publicado }); ui.ok(p.publicado ? 'Novedad despublicada' : 'Novedad publicada'); st.reload() } catch (e) { ui.err(e) }
  }
  return (
    <Async state={st}>
      {({ posts, media }) => editando ? (
        <Editor post={editando} media={media} reloadMedia={st.reload}
          onBack={(recargar) => { setEditando(null); if (recargar) st.reload() }}
          onSaved={() => { setEditando(null); st.reload() }} />
      ) : (
        <>
          <PageHeader title="Novedades" subtitle="Anuncios, guías y noticias de tu negocio">
            <Btn onClick={() => setEditando({ titulo: '', slug: '', resumen: '', contenido: '', imagen_id: null, etiqueta: '', publicado: false, fecha: null })}><Plus className="h-4 w-4" /> Nueva novedad</Btn>
          </PageHeader>
          {posts.length === 0 ? <p className="card p-8 text-center text-muted">Aún no tienes novedades.</p> : (
            <ul className="space-y-3">
              {posts.map((p) => (
                <li key={p.id} className="card flex flex-col gap-3 p-4 sm:flex-row sm:items-center">
                  <button type="button" onClick={() => setEditando(p)} className="min-w-0 flex-1 text-left">
                    <p className="truncate font-bold">{p.titulo}</p>
                    <p className="mt-0.5 flex flex-wrap items-center gap-2 text-sm text-muted">
                      <Badge tone={p.publicado ? 'green' : 'amber'}>{p.publicado ? 'Publicada' : 'Borrador'}</Badge>
                      {p.etiqueta && <Badge tone="blue">{p.etiqueta}</Badge>}
                      <span>{fechaHora(p.fecha)}</span>
                    </p>
                  </button>
                  <div className="flex gap-2">
                    <Btn variant="secondary" className="min-h-10 px-3 py-2" onClick={() => alternar(p)}>
                      {p.publicado ? <><EyeOff className="h-4 w-4" /> Despublicar</> : <><Eye className="h-4 w-4" /> Publicar</>}
                    </Btn>
                    <Btn variant="secondary" className="min-h-10 px-3 py-2" onClick={() => setEditando(p)}>Editar</Btn>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </>
      )}
    </Async>
  )
}
