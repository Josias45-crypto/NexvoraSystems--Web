import { Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import rehypeSanitize from 'rehype-sanitize'

// Seguridad (XSS): react-markdown NO interpreta HTML crudo (se muestra como texto) y además se
// pasa rehype-sanitize (lista blanca de etiquetas/atributos; bloquea javascript: en enlaces e imágenes).
// Prohibido usar dangerouslySetInnerHTML con contenido de usuario.
const components = {
  a: ({ href = '', children }) => {
    if (href.startsWith('/') && !href.startsWith('//')) return <Link to={href}>{children}</Link>
    return (
      <a href={href} target="_blank" rel="noopener noreferrer nofollow">
        {children}
      </a>
    )
  },
  // El título del post es el h1; los "#" del markdown bajan a h2.
  h1: ({ children }) => <h2>{children}</h2>,
}

export default function Markdown({ children }) {
  return (
    <ReactMarkdown rehypePlugins={[rehypeSanitize]} components={components}>
      {children || ''}
    </ReactMarkdown>
  )
}
