"""Cobertura "desde Huánuco llegamos a todo el Perú", meta description del inicio y enlaces de los problemas

- Barrido (conserva el resto del texto, aunque se haya editado en el panel) de las frases
  "presencial en Huánuco y Tocache, y online/remoto en todo el Perú" en settings, conocimiento del bot,
  servicios, productos y novedades. No toca "Tienda en línea", "Pago en línea", etc.
- Pisa `texto_seo_inicio` con la meta description nueva (≤ 155 caracteres).
- `texto_problemas`: agrega la 4.ª columna (enlace) a las tarjetas conocidas que no la tengan.

Revision ID: 0009
Revises: 0008
"""
import re

from alembic import op
import sqlalchemy as sa

revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None

NUEVA = 'Desde Huánuco llegamos a todo el Perú'
SEO_INICIO = ('Software a medida, bots de WhatsApp y asistentes de IA que atienden y agendan por ti 24/7. '
              'Desde Huánuco llegamos a todo el Perú. Diagnóstico gratis.')

_FUERA = r'(?:online|remot[ao]|en línea|a distancia)'
REGLAS = [
    # "atendemos (de forma) presencial en Huánuco (y Tocache), y online/de forma remota en todo el Perú"
    (re.compile(r'(?:(?:[Aa]tendemos|[Aa]tención|[Aa]tiende)\s+(?:de forma\s+)?)?[Pp]resencial(?:es)?\s+en\s+Huánuco'
                r'(?:\s+y\s+Tocache)?\s*[,;]?\s*(?:y\s+)?(?:de forma\s+)?' + _FUERA + r'\s+en\s+todo\s+el\s+Perú'),
     lambda m: NUEVA if m.group(0)[0].isupper() else NUEVA[0].lower() + NUEVA[1:]),
    # "negocios ... en Huánuco y Tocache (presencial) y (en) todo el Perú (online)"
    (re.compile(r'(negocios y empresas|negocios)\s+en\s+Huánuco(?:\s+y\s+Tocache)?\s*\(presencial\)\s+y\s+(?:en\s+)?'
                r'todo\s+el\s+Perú\s*\(online\)'),
     lambda m: f'{m.group(1)}. {NUEVA}'),
]

DESTINOS = {
    'Mensajes sin responder': '/servicios/bot-ia',
    'Siempre las mismas preguntas': '/productos#bot-preguntas-frecuentes',
    'Citas y pedidos en el cuaderno': '/productos#agenda-citas',
    'Caja y stock a ojo': '/productos#inventario-caja',
    'Tareas repetitivas': '/servicios/automatizacion',
    'Nadie te encuentra en internet': '/servicios/landing-page',
}

settings = sa.table('settings', sa.column('clave'), sa.column('valor'))
knowledge = sa.table('knowledge_entries', sa.column('id'), sa.column('titulo'), sa.column('contenido'))
services = sa.table('services', sa.column('id'), sa.column('nombre'), sa.column('descripcion'),
                    sa.column('incluye_basico'), sa.column('nota_precio'))
posts = sa.table('posts', sa.column('id'), sa.column('titulo'), sa.column('resumen'), sa.column('contenido'))
products = sa.table('products', sa.column('id'), sa.column('nombre'), sa.column('problema'), sa.column('beneficios'),
                    sa.column('incluye'), sa.column('no_incluye'), sa.column('nota'))


def _barrer(texto):
    for patron, nuevo in REGLAS:
        texto = patron.sub(nuevo, texto)
    return texto


def _barrer_tabla(conn, tabla, campos):
    for fila in conn.execute(sa.select(tabla.c.id, *[tabla.c[c] for c in campos])).mappings().all():
        nuevos = {c: _barrer(fila[c]) for c in campos if fila[c] and _barrer(fila[c]) != fila[c]}
        if nuevos:
            conn.execute(sa.update(tabla).where(tabla.c.id == fila['id']).values(**nuevos))


def _con_destinos(valor):
    lineas = []
    for linea in valor.split('\n'):
        campos = [c.strip() for c in linea.split('|')]
        if len(campos) == 3 and campos[0] in DESTINOS:
            linea = f'{linea.rstrip()} | {DESTINOS[campos[0]]}'
        lineas.append(linea)
    return '\n'.join(lineas)


def upgrade() -> None:
    conn = op.get_bind()

    for clave, valor in conn.execute(sa.select(settings.c.clave, settings.c.valor)).all():
        if valor and _barrer(valor) != valor:
            conn.execute(sa.update(settings).where(settings.c.clave == clave).values(valor=_barrer(valor)))
    _barrer_tabla(conn, knowledge, ['titulo', 'contenido'])
    _barrer_tabla(conn, services, ['nombre', 'descripcion', 'incluye_basico', 'nota_precio'])
    _barrer_tabla(conn, posts, ['titulo', 'resumen', 'contenido'])
    _barrer_tabla(conn, products, ['nombre', 'problema', 'beneficios', 'incluye', 'no_incluye', 'nota'])

    # Meta description del inicio: se pisa siempre (también si se editó en el panel).
    if conn.execute(sa.select(settings.c.valor).where(settings.c.clave == 'texto_seo_inicio')).first() is None:
        conn.execute(sa.insert(settings).values(clave='texto_seo_inicio', valor=SEO_INICIO))
    else:
        conn.execute(sa.update(settings).where(settings.c.clave == 'texto_seo_inicio').values(valor=SEO_INICIO))

    fila = conn.execute(sa.select(settings.c.valor).where(settings.c.clave == 'texto_problemas')).first()
    if fila and fila[0]:
        conn.execute(sa.update(settings).where(settings.c.clave == 'texto_problemas').values(valor=_con_destinos(fila[0])))


def downgrade() -> None:
    pass
