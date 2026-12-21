import { Link } from 'react-router-dom'
import { useSite } from '../lib/site.jsx'

export default function Logo({ light = false, onClick }) {
  const { marca } = useSite()
  const [first, ...rest] = marca.split(' ')
  return (
    <Link to="/" onClick={onClick} className="flex items-center gap-2.5" aria-label={`${marca}, ir al inicio`}>
      <img src="/logo-96.png" alt="" width="36" height="36" className="h-9 w-9 rounded-lg" />
      <span className={`text-[17px] font-extrabold tracking-tight ${light ? 'text-white' : 'text-navy'}`}>
        {first}
        {rest.length > 0 && <span className={light ? 'text-cyan' : 'text-brand'}> {rest.join(' ')}</span>}
      </span>
    </Link>
  )
}
