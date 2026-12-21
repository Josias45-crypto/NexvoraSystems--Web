// Iconos por slug de servicio (solo presentación; el contenido viene de la API).
import {
  Bot,
  Workflow,
  MousePointerClick,
  Globe,
  Boxes,
  ShoppingCart,
  Sparkles,
  MessageCircleWarning,
  Repeat,
  NotebookPen,
  PackageSearch,
  Timer,
  SearchX,
  Zap,
  ShieldCheck,
  Wallet,
  Moon,
  LayoutDashboard,
  Heart,
  Cpu,
  LifeBuoy,
  Ruler,
} from 'lucide-react'

const SERVICE_ICONS = {
  'bot-ia': Bot,
  automatizacion: Workflow,
  'landing-page': MousePointerClick,
  'web-corporativa': Globe,
  'sistema-a-medida': Boxes,
  boticasalud: ShoppingCart,
}
export const serviceIcon = (slug) => SERVICE_ICONS[slug] || Sparkles

// Iconos rotativos para listas de texto editables (problemas, beneficios, valores).
export const PROBLEM_ICONS = [MessageCircleWarning, Repeat, NotebookPen, PackageSearch, Timer, SearchX]
export const BENEFIT_ICONS = [Zap, PackageSearch, Wallet, Moon, LayoutDashboard, ShieldCheck]
export const VALUE_ICONS = [Ruler, Cpu, Heart, LifeBuoy]
export const pick = (arr, i) => arr[i % arr.length]
