import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { Lock } from 'lucide-react'
import { useAuth } from '../AdminApp.jsx'
import { Btn, Field, Input } from '../ui.jsx'

export default function Login() {
  const { user, login, aviso } = useAuth()
  const nav = useNavigate()
  const { state } = useLocation()
  const [f, setF] = useState({ usuario: '', password: '' })
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)

  if (user) return <Navigate to={state?.from?.startsWith('/admin') ? state.from : '/admin'} replace />

  async function submit(e) {
    e.preventDefault()
    setError('')
    setCargando(true)
    try {
      await login(f.usuario.trim(), f.password)
      nav(state?.from?.startsWith('/admin') ? state.from : '/admin', { replace: true })
    } catch (err) {
      setError(err.status === 401 ? 'Credenciales inválidas.' : err.message)
      setF((v) => ({ ...v, password: '' }))
    } finally {
      setCargando(false)
    }
  }

  return (
    <div className="flex min-h-dvh items-center justify-center bg-mist p-4">
      <form onSubmit={submit} className="card w-full max-w-sm space-y-5 p-7">
        <div className="text-center">
          <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-brand to-cyan text-white">
            <Lock className="h-6 w-6" />
          </span>
          <h1 className="mt-4 text-2xl font-extrabold">Panel de Nexvora</h1>
          <p className="mt-1 text-sm text-muted">Acceso solo para administración</p>
        </div>
        {aviso && <p className="rounded-xl bg-amber-50 p-3 text-sm font-medium text-amber-800" role="status">{aviso}</p>}
        {error && <p className="rounded-xl bg-red-50 p-3 text-sm font-medium text-red-700" role="alert">{error}</p>}
        <Field label="Usuario">
          <Input value={f.usuario} onChange={(e) => setF({ ...f, usuario: e.target.value })} autoComplete="username" required maxLength={100} autoFocus />
        </Field>
        <Field label="Contraseña">
          <Input type="password" value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} autoComplete="current-password" required maxLength={128} />
        </Field>
        <Btn type="submit" loading={cargando} className="w-full">
          Ingresar
        </Btn>
      </form>
    </div>
  )
}
