import { AlertCircle, RefreshCw } from 'lucide-react'

export function Skeleton({ className = '' }) {
  return <div className={`animate-pulse rounded-xl bg-slate-200/70 ${className}`} aria-hidden="true" />
}

export function PageLoading() {
  return (
    <div className="container-nx py-20" role="status" aria-live="polite">
      <span className="sr-only">Cargando…</span>
      <Skeleton className="h-6 w-32" />
      <Skeleton className="mt-5 h-12 w-3/4 max-w-xl" />
      <Skeleton className="mt-4 h-5 w-full max-w-2xl" />
      <Skeleton className="mt-2 h-5 w-2/3 max-w-xl" />
      <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <Skeleton className="h-48" />
        <Skeleton className="h-48" />
        <Skeleton className="h-48" />
      </div>
    </div>
  )
}

export function ErrorState({ message = 'No pudimos cargar esta información.' }) {
  return (
    <div className="container-nx py-20">
      <div className="card mx-auto flex max-w-lg flex-col items-center p-8 text-center" role="alert">
        <AlertCircle className="h-10 w-10 text-brand" aria-hidden="true" />
        <p className="mt-4 text-lg font-semibold">{message}</p>
        <p className="mt-1 text-muted">Revisa tu conexión e inténtalo de nuevo.</p>
        <button type="button" onClick={() => window.location.reload()} className="btn btn-secondary mt-6">
          <RefreshCw className="h-4 w-4" aria-hidden="true" /> Reintentar
        </button>
      </div>
    </div>
  )
}
