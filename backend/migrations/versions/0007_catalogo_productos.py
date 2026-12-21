"""Fase 7: catálogo de productos, BoticaSalud (antes VendeMás), horario 8:00–19:00 y textos de venta

- Crea la tabla `products` (el seed la llena; el panel la edita).
- Renombra VendeMás → BoticaSalud (servicio, imágenes y claves `texto_vendemas_*`).
- Textos: solo reemplaza un valor si sigue siendo el original del seed (no pisa lo editado en el panel).
  Excepciones, que se pisan siempre: perfil del fundador (`fundador_bio`, `fundador_historia`, entrada
  "Josias, fundador y CEO" del bot) y horario (`horario_atencion`, entrada "Horario de atención").
- Barrido: "VendeMas/VendeMás" → "BoticaSalud" y "pequeños (y medianos) negocios" → "negocios y empresas"
  en settings, conocimiento, servicios y novedades.
- Disponibilidad de citas: si la tabla está vacía, la deja de lunes a sábado 8:00–19:00 (30 min); si ya tiene datos, no la toca.

Revision ID: 0007
Revises: 0006
"""
from alembic import op
import sqlalchemy as sa

revision = '0007'
down_revision = '0006'
branch_labels = None
depends_on = None

SIEMPRE = ['fundador_bio', 'fundador_historia', 'horario_atencion']

# clave: (valor original del seed, valor nuevo)
CAMBIOS = {'empresa_descripcion': ('Empresa de software en Huánuco, Perú.',
                         'Empresa de software en Huánuco que llega a todo el Perú.'),
 'empresa_cobertura': ('Pequeños y medianos negocios en Huánuco y Tocache (presencial) y todo el Perú '
                       '(online).',
                       'Desde Huánuco llegamos a todo el Perú, a negocios y empresas de cualquier rubro.'),
 'horario_atencion': ('Lunes a sábado de 9:00 a 19:00', 'Lunes a sábado, de 8:00 a 19:00 (hora de Perú)'),
 'fundador_bio': ('Estudia Ingeniería de Software con Inteligencia Artificial. Ha construido software para '
                  'empresas mineras y asistentes de IA para pequeños negocios.',
                  'Estudia Ingeniería de Software con Inteligencia Artificial. Ha construido software para '
                  'el sector minero y asistentes de IA para negocios y empresas.'),
 'fundador_historia': ('Soy Josias, fundador de Nexvora Systems. Estudio Ingeniería de Software con '
                       'Inteligencia Artificial y llevo años construyendo software para negocios reales, '
                       'desde sistemas de gestión para empresas mineras hasta asistentes de IA para pequeños '
                       'negocios.\n'
                       '\n'
                       'No tengo un título colgado en la pared todavía, pero sí la costumbre de seguir '
                       'aprendiendo y de meterme a fondo en el problema real de cada cliente antes de '
                       'proponer una solución.\n'
                       '\n'
                       'Eso es lo que más me importa: que lo que construya de verdad te sirva.',
                       'Soy Josias, fundador de Nexvora Systems. Estudio Ingeniería de Software con '
                       'Inteligencia Artificial y llevo años construyendo software para negocios y empresas, '
                       'desde sistemas de gestión para el sector minero hasta asistentes de IA que atienden '
                       'y venden por ti.\n'
                       '\n'
                       'Me enfoco en lo que de verdad importa: entender el problema real de cada cliente '
                       'antes de proponer una solución, y construir con las herramientas más actuales de '
                       'software e inteligencia artificial, que aprendo y pruebo todos los días.\n'
                       '\n'
                       'Eso es lo que más me importa: que lo que construyo de verdad te sirva. Cuéntame qué '
                       'necesitas y lo vemos en un diagnóstico gratuito.'),
 'texto_hero_etiqueta': ('Software e IA para negocios en Huánuco, Tocache y todo el Perú',
                         'Software e IA: desde Huánuco llegamos a todo el Perú'),
 'texto_hero_titulo': ('Asistentes de IA que atienden, venden y agendan por ti, 24/7',
                       'Deja de perder clientes por no responder a tiempo'),
 'texto_hero_subtitulo': ('Mientras tú te enfocas en tu negocio, tu asistente responde a tus clientes, toma '
                          'sus datos y agenda citas, incluso fuera de horario. También automatizamos tus '
                          'tareas repetitivas y creamos software a la medida de cómo trabajas.',
                          'Tu asistente de IA responde por WhatsApp, toma los datos del cliente y agenda '
                          'citas. De día y de noche. Tú te dedicas a vender.'),
 'texto_hero_puntos': ('Diagnóstico gratis de 20–30 minutos\n'
                       'Hecho a medida, sin plantillas\n'
                       'Soporte continuo después de la entrega',
                       'Diagnóstico gratis de 20–30 minutos\n'
                       'Precios claros, desde S/500\n'
                       'Soporte después de la entrega'),
 'texto_problemas_subtitulo': ('Los problemas del día a día que le quitan tiempo y ventas a tu negocio, y '
                               'cómo los resolvemos.',
                               'Lo que le quita tiempo y ventas a tu negocio, y cómo lo resolvemos.'),
 'texto_problemas': ('Mensajes sin responder | Te escriben de noche o mientras atiendes, y cuando respondes '
                     'el cliente ya compró en otro lado. | Un asistente de IA responde al instante, a '
                     'cualquier hora.\n'
                     'Siempre las mismas preguntas | Precios, horarios, ubicación… respondes lo mismo todos '
                     'los días. | Tu asistente responde las preguntas frecuentes y tú te dedicas a vender.\n'
                     'Citas y pedidos en el cuaderno | Se cruzan horarios y se pierden datos de clientes. | '
                     'Agenda y registro automáticos, todo ordenado en un solo lugar.\n'
                     'Caja y stock a ojo | No sabes con certeza cuánto vendiste ni qué está por vencer. | Un '
                     'sistema de ventas con inventario, alertas y cuadre de caja.\n'
                     'Tareas repetitivas | Pasar ventas a Excel, enviar recordatorios, armar reportes… | Las '
                     'automatizamos para que recuperes horas cada semana.\n'
                     'Sin presencia en internet | Tus clientes te buscan y no te encuentran. | Una web '
                     'profesional que muestra tu negocio y lleva a tus clientes a WhatsApp.',
                     'Mensajes sin responder | Te escriben de noche o mientras atiendes. Cuando respondes, '
                     'ya compraron en otro lado. | Un asistente de IA responde al instante, a cualquier '
                     'hora.\n'
                     'Siempre las mismas preguntas | Precios, horarios, ubicación… todos los días lo mismo. '
                     '| Tu asistente responde por ti y tú te dedicas a vender.\n'
                     'Citas y pedidos en el cuaderno | Se cruzan horarios y se pierden datos de clientes. | '
                     'Agenda y registro automáticos, todo en un solo lugar.\n'
                     'Caja y stock a ojo | No sabes cuánto vendiste ni qué está por vencer. | Ventas, '
                     'inventario con alertas y caja cuadrada cada día.\n'
                     'Tareas repetitivas | Pasar ventas a Excel, mandar recordatorios, armar reportes… | Las '
                     'automatizamos y recuperas horas cada semana.\n'
                     'Nadie te encuentra en internet | Tus clientes te buscan y no te ven. | Una web que '
                     'muestra tu negocio y lleva a tus clientes a WhatsApp.'),
 'texto_servicios_titulo': ('Soluciones a la medida de tu negocio',
                            'Soluciones para tu negocio, con precio claro'),
 'texto_servicios_subtitulo': ('Precios claros desde el inicio. Cada servicio parte de una versión básica y '
                               'le sumas solo lo que necesitas.',
                               'Parte de una versión básica y suma solo lo que necesitas.'),
 'texto_servicios_nota': ('Precios referenciales de la versión básica. El precio final y el plazo se '
                          'confirman en la reunión de diagnóstico gratis.',
                          'Precios referenciales de la versión básica. El precio final se confirma en el '
                          'diagnóstico gratuito.'),
 'texto_servicio_cta_subtitulo': ('Agenda tu diagnóstico gratis: entendemos tu caso y te damos el precio '
                                  'final y el plazo exacto.',
                                  'Agenda tu diagnóstico gratis: entendemos tu caso, te damos el precio '
                                  'final y acordamos los tiempos.'),
 'texto_proceso_pasos': ('Diagnóstico gratis | Conversamos 20–30 minutos por Google Meet, Zoom o '
                         'videollamada de WhatsApp para entender tu negocio y tu problema.\n'
                         'Propuesta clara | Te enviamos una propuesta con el precio final y el plazo. Sin '
                         'sorpresas.\n'
                         'Adelanto del 50% | Con el adelanto empezamos a trabajar en tu proyecto.\n'
                         'Desarrollo con avances | Te mostramos avances para que opines y ajustemos a '
                         'tiempo.\n'
                         'Entrega y capacitación | Te entregamos la solución funcionando y te enseñamos a '
                         'usarla.\n'
                         'Soporte y mejoras | Seguimos contigo: resolvemos dudas y mejoramos lo que haga '
                         'falta.',
                         'Diagnóstico gratis | Conversamos 20–30 minutos por Google Meet, Zoom o '
                         'videollamada de WhatsApp para entender tu negocio y tu problema.\n'
                         'Propuesta clara | Te enviamos el precio final y los tiempos acordados. Sin '
                         'sorpresas.\n'
                         'Adelanto del 50% | Con el adelanto empezamos a trabajar en tu proyecto.\n'
                         'Desarrollo con avances | Te mostramos avances para que opines y ajustemos a '
                         'tiempo.\n'
                         'Entrega y capacitación | Te entregamos la solución funcionando y te enseñamos a '
                         'usarla.\n'
                         'Soporte y mejoras | Seguimos contigo: resolvemos dudas y mejoramos lo que haga '
                         'falta.'),
 'texto_cta_subtitulo': ('En 20–30 minutos entendemos tu negocio y te decimos con claridad cómo podemos '
                         'ayudarte y cuánto costaría. Sin compromiso.',
                         'En 20–30 minutos entendemos tu negocio y te decimos cómo ayudarte y cuánto '
                         'costaría. Sin compromiso. Atendemos de lunes a sábado, de 8:00 a 19:00.'),
 'texto_nosotros_titulo': ('Tecnología a la medida de los negocios del Perú',
                           'Tecnología a la medida de tu negocio'),
 'texto_nosotros_intro': ('Nexvora Systems es una empresa de software de Huánuco. Creamos asistentes de IA, '
                          'automatizaciones y sistemas a medida para pequeños y medianos negocios: atendemos '
                          'de forma presencial en Huánuco y Tocache, y online en todo el Perú.',
                          'Nexvora Systems es una empresa de software de Huánuco. Desde Huánuco llegamos a '
                          'todo el Perú con asistentes de IA, automatizaciones y sistemas a medida para '
                          'negocios y empresas.'),
 'texto_contacto_subtitulo': ('Cuéntanos qué necesitas y te respondemos por WhatsApp. El diagnóstico es '
                              'gratis y sin compromiso.',
                              'Cuéntanos qué necesitas y te respondemos por WhatsApp, de lunes a sábado, de '
                              '8:00 a 19:00 (hora de Perú). El diagnóstico es gratis y sin compromiso.'),
 'texto_footer': ('Asistentes de IA, automatizaciones y software a medida. Atendemos presencial en Huánuco y '
                  'Tocache, y online en todo el Perú.',
                  'Asistentes de IA, automatizaciones y software a medida. Desde Huánuco llegamos a todo el '
                  'Perú.'),
 'texto_seo_titulo_inicio': ('Desarrollo de software y asistentes de IA en Huánuco y todo el Perú',
                             'Software y asistentes de IA desde Huánuco para todo el Perú'),
 'texto_seo_inicio': ('Software a medida, bots de WhatsApp y asistentes de IA que atienden y agendan por tu '
                      'negocio 24/7. Atención presencial en Huánuco y Tocache, y online en todo el Perú. '
                      'Diagnóstico gratis.',
                      'Software a medida, bots de WhatsApp y asistentes de IA que atienden y agendan por tu '
                      'negocio 24/7. Desde Huánuco y Tocache llegamos a todo el Perú. Diagnóstico gratis.'),
 'texto_seo_servicios': ('Bots de IA y WhatsApp, automatizaciones, landing pages, webs corporativas y '
                         'sistemas a medida con precios claros desde el inicio. Presencial en Huánuco y '
                         'Tocache; online en todo el Perú.',
                         'Bots de IA y WhatsApp, automatizaciones, landing pages, webs y sistemas a medida '
                         'con precios claros desde el inicio. Desde Huánuco llegamos a todo el Perú.'),
 'texto_seo_nosotros': ('Nexvora Systems es una empresa de software de Huánuco: atendemos presencial en '
                        'Huánuco y Tocache y de forma remota en todo el Perú. Conoce a su fundador.',
                        'Nexvora Systems es una empresa de software de Huánuco que llega a todo el Perú. '
                        'Conoce a su fundador.'),
 'texto_seo_contacto': ('Escríbenos por WhatsApp y agenda tu diagnóstico gratis. Nexvora Systems, Huánuco: '
                        'atención presencial en Huánuco y Tocache, y online en todo el Perú.',
                        'Escríbenos por WhatsApp y agenda tu diagnóstico gratis. Nexvora Systems, desde '
                        'Huánuco llegamos a todo el Perú. Lunes a sábado, de 8:00 a 19:00.')}

# clave vieja: (clave nueva, valor original, valor nuevo)
RENOMBRES = {'texto_vendemas_etiqueta': ('texto_boticasalud_etiqueta', 'Producto Nexvora', 'Sistema de ventas'),
 'texto_vendemas_titulo': ('texto_boticasalud_titulo',
                           'VendeMas: el sistema de ventas para tu botica o tienda',
                           'BoticaSalud: tus ventas, tu stock y tu caja bajo control'),
 'texto_vendemas_subtitulo': ('texto_boticasalud_subtitulo',
                              'Registra ventas en segundos, controla tu inventario con alertas de '
                              'vencimiento y cuadra tu caja sin estrés. Cada noche recibes el reporte del '
                              'día en tu WhatsApp.',
                              'Vende en segundos, sabe qué está por vencer y cuadra la caja sin estrés. Cada '
                              'noche recibes el reporte del día en tu WhatsApp.'),
 'texto_vendemas_beneficios': ('texto_boticasalud_beneficios',
                               'Ventas rápidas | Registra cada venta en segundos con 4 métodos de pago.\n'
                               'Inventario bajo control | Alertas de productos por vencer para que no '
                               'pierdas mercadería.\n'
                               'Caja cuadrada | Cuadre de caja diario: sabes cuánto entró y por qué medio.\n'
                               'Reporte nocturno | Cada noche te llega el resumen del día por WhatsApp, '
                               'estés donde estés.\n'
                               'Panel de administración | Revisa ventas, productos e historial desde un solo '
                               'lugar.',
                               'Ventas rápidas | Registra cada venta en segundos con 4 métodos de pago.\n'
                               'Inventario bajo control | Alertas de productos por vencer para no perder '
                               'mercadería.\n'
                               'Caja cuadrada | Sabes cuánto entró y por qué medio.\n'
                               'Reporte nocturno | El resumen del día te llega por WhatsApp, estés donde '
                               'estés.\n'
                               'Panel de administración | Ventas, productos e historial en un solo lugar.'),
 'texto_vendemas_beneficios_titulo': ('texto_boticasalud_beneficios_titulo',
                                      'Todo lo que necesitas para vender con orden',
                                      'Todo lo que necesitas para vender con orden'),
 'texto_vendemas_para_quien': ('texto_boticasalud_para_quien',
                               'Pensado para boticas y tiendas que quieren vender con orden.',
                               'Dos versiones: BoticaSalud (boticas) y AuraModa (tiendas de ropa y '
                               'accesorios).'),
 'texto_vendemas_cta': ('texto_boticasalud_cta',
                        'Quiero VendeMas en mi negocio',
                        'Quiero este sistema en mi negocio'),
 'texto_seo_titulo_vendemas': ('texto_seo_titulo_boticasalud',
                               'VendeMas, sistema de ventas para boticas y tiendas',
                               'BoticaSalud, sistema de ventas para boticas (y AuraModa para tiendas de '
                               'ropa)'),
 'texto_seo_vendemas': ('texto_seo_boticasalud',
                        'VendeMas, sistema de ventas para boticas y tiendas: inventario con alertas de '
                        'vencimiento, cuadre de caja y reporte diario por WhatsApp.',
                        'BoticaSalud, sistema de ventas para boticas: inventario con alertas de vencimiento, '
                        'cuadre de caja y reporte diario por WhatsApp. También en versión AuraModa para '
                        'tiendas de ropa y accesorios.')}

# (categoría, título): (contenido original, contenido nuevo)
CONOCIMIENTO = {('empresa', 'Quiénes somos'): ('Nexvora Systems es una empresa de software en Huánuco, Perú. Atiende a '
                                'pequeños y medianos negocios en Huánuco y Tocache (presencial) y en todo el '
                                'Perú (online).',
                                'Nexvora Systems es una empresa de software en Huánuco, Perú. Desde Huánuco '
                                'llegamos a todo el Perú con soluciones para negocios y empresas.'),
 ('fundador', 'Josias, fundador y CEO'): ('Estudia Ingeniería de Software con Inteligencia Artificial. Ha '
                                          'construido software para empresas mineras y asistentes de IA para '
                                          'pequeños negocios. Stack: Python, FastAPI, React, Node.js, '
                                          'integración de IA.',
                                          'Estudia Ingeniería de Software con Inteligencia Artificial. Ha '
                                          'construido software para el sector minero y asistentes de IA para '
                                          'negocios y empresas. Se enfoca en entender el problema real de '
                                          'cada cliente antes de proponer una solución y construye con las '
                                          'herramientas más actuales de software e IA. Stack: Python, '
                                          'FastAPI, React, Node.js, integración de IA.'),
 ('horario', 'Horario de atención'): ('Lunes a sábado de 9:00 a 19:00. Respuesta el mismo día hábil.',
                                      'Lunes a sábado, de 8:00 a 19:00 (hora de Perú). Respuesta el mismo '
                                      'día hábil.'),
 ('proceso', 'Proceso de trabajo'): ('1) Reunión de diagnóstico gratis por Google Meet, Zoom o videollamada '
                                     'de WhatsApp (20–30 min). 2) Propuesta con precio final y plazo. 3) '
                                     'Adelanto del 50% para iniciar. 4) Desarrollo con avances. 5) Entrega + '
                                     'capacitación. 6) Soporte y mejoras.',
                                     '1) Reunión de diagnóstico gratis por Google Meet, Zoom o videollamada '
                                     'de WhatsApp (20–30 min). 2) Propuesta con precio final y tiempos '
                                     'acordados. 3) Adelanto del 50% para iniciar. 4) Desarrollo con '
                                     'avances. 5) Entrega + capacitación. 6) Soporte y mejoras.'),
 ('reglas_bot', 'Tono'): ('Español peruano, tuteo, cálido y profesional, mensajes cortos.',
                          'Español peruano, tuteo, cercano y persuasivo, como un especialista en ventas. '
                          'Frases cortas. Conecta con el problema real del cliente antes de ofrecer algo.'),
 ('reglas_bot', 'Honestidad'): ('Persuasivo pero honesto: nunca inventar funciones, plazos, clientes ni '
                                'precios fuera de la fórmula.',
                                'Persuasivo pero honesto: nunca inventar funciones, plazos, clientes, '
                                'testimonios, cifras ni precios fuera de los definidos (catálogo, servicios, '
                                'extras y fórmula).'),
 ('reglas_bot', 'Flujo de conversación'): ('Saludar → entender el negocio y el problema → explicar cómo '
                                           'Nexvora lo resuelve y el beneficio (tiempo, ventas, orden) → dar '
                                           'rango aproximado con la fórmula → aclarar que el precio final se '
                                           'define en la reunión → proponer reunión gratis → pedir nombre, '
                                           'celular, negocio y necesidad (correo opcional) y guardarlos → '
                                           'ofrecer horarios libres reales (solo los que entrega la '
                                           'herramienta) → cuando el cliente elija uno, confirmar la cita '
                                           'con fecha y hora.',
                                           'Saludar → entender el negocio y su problema real → proponer el '
                                           'producto o servicio que lo resuelve y su beneficio (tiempo, '
                                           'ventas, orden) → dar el precio "desde" del catálogo o el rango '
                                           'de la fórmula → aclarar que el precio final y los tiempos se '
                                           'acuerdan en el diagnóstico gratuito → proponer el diagnóstico '
                                           'gratis → pedir nombre, celular, negocio y necesidad (correo '
                                           'opcional) y guardarlos → ofrecer horarios libres reales (solo '
                                           'los que entrega la herramienta) → cuando el cliente elija uno, '
                                           'confirmar la cita con fecha y hora.'),
 ('reglas_bot', 'Precios'): ('Nunca dar precio cerrado; siempre un rango aproximado calculado con la '
                             'fórmula.',
                             'Nunca dar precio cerrado. Del catálogo puedes citar el precio "desde". Para '
                             'combinar con extras o complejidad, da un rango calculado con la fórmula. El '
                             'precio final se define en el diagnóstico gratuito.')}

SERVICIO = {'nombre': ('VendeMas (sistema de ventas para boticas y tiendas)', 'BoticaSalud (sistema de ventas)'),
 'descripcion': ('Un sistema para cobrar y llevar el control de tu botica o tienda: ventas, stock y caja del '
                 'día. Sabes qué se vende, qué se vence y cuánto ganaste.',
                 'Un sistema de ventas para tu botica (BoticaSalud) o tu tienda de ropa y accesorios '
                 '(AuraModa): ventas, stock y caja del día. Sabes qué se vende, qué se vence y cuánto '
                 'ganaste.')}

BARRIDO = [
    ('VendeMás', 'BoticaSalud'),
    ('VendeMas', 'BoticaSalud'),
    ('pequeños y medianos negocios', 'negocios y empresas'),
    ('pequeñas y medianas empresas', 'negocios y empresas'),
    ('pequeños negocios', 'negocios y empresas'),
]

settings = sa.table('settings', sa.column('clave'), sa.column('valor'))
knowledge = sa.table(
    'knowledge_entries', sa.column('id'), sa.column('categoria'), sa.column('titulo'), sa.column('contenido'), sa.column('activo')
)
services = sa.table(
    'services', sa.column('id'), sa.column('slug'), sa.column('nombre'), sa.column('descripcion'),
    sa.column('incluye_basico'), sa.column('nota_precio'),
)
media = sa.table('media', sa.column('uso'))
posts = sa.table('posts', sa.column('id'), sa.column('titulo'), sa.column('resumen'), sa.column('contenido'))
availability = sa.table(
    'availability', sa.column('dia_semana'), sa.column('hora_inicio', sa.Time()), sa.column('hora_fin', sa.Time()), sa.column('minutos_por_cita')
)


def _barrer(texto):
    for a, b in BARRIDO:
        texto = texto.replace(a, b)
    return texto


def _barrer_tabla(conn, tabla, campos):
    for fila in conn.execute(sa.select(tabla.c.id, *[tabla.c[c] for c in campos])).mappings().all():
        nuevos = {c: _barrer(fila[c]) for c in campos if fila[c] and _barrer(fila[c]) != fila[c]}
        if nuevos:
            conn.execute(sa.update(tabla).where(tabla.c.id == fila['id']).values(**nuevos))


def upgrade() -> None:
    conn = op.get_bind()

    op.create_table(
        'products',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('nombre', sa.String(150), nullable=False),
        sa.Column('slug', sa.String(150), nullable=False),
        sa.Column('problema', sa.Text(), nullable=False, server_default=''),
        sa.Column('beneficios', sa.Text(), nullable=False, server_default=''),
        sa.Column('incluye', sa.Text(), nullable=False, server_default=''),
        sa.Column('no_incluye', sa.Text(), nullable=False, server_default=''),
        sa.Column('nota', sa.Text(), nullable=False, server_default=''),
        sa.Column('precio_desde', sa.Integer(), nullable=False),
        sa.Column('mantenimiento_mensual', sa.Integer(), nullable=True),
        sa.Column('activo', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('orden', sa.Integer(), nullable=False, server_default='0'),
    )
    op.create_index('ix_products_slug', 'products', ['slug'], unique=True)

    # --- Servicio y galería: VendeMás → BoticaSalud ---
    if conn.execute(sa.select(services.c.id).where(services.c.slug == 'boticasalud')).first() is None:
        conn.execute(sa.update(services).where(services.c.slug == 'vendemas').values(slug='boticasalud', nombre=SERVICIO['nombre'][1]))
        viejo, nuevo = SERVICIO['descripcion']
        conn.execute(
            sa.update(services).where(services.c.slug == 'boticasalud', services.c.descripcion == viejo).values(descripcion=nuevo)
        )
    conn.execute(sa.update(media).where(media.c.uso == 'servicio_vendemas').values(uso='servicio_boticasalud'))

    # --- Textos: renombrar claves texto_vendemas_* ---
    for clave_vieja, (clave_nueva, original, nuevo) in RENOMBRES.items():
        fila = conn.execute(sa.select(settings.c.valor).where(settings.c.clave == clave_vieja)).first()
        if fila is None:
            continue
        existe = conn.execute(sa.select(settings.c.valor).where(settings.c.clave == clave_nueva)).first()
        if existe is None:
            conn.execute(sa.insert(settings).values(clave=clave_nueva, valor=nuevo if fila[0] == original else fila[0]))
        conn.execute(sa.delete(settings).where(settings.c.clave == clave_vieja))

    # --- Textos: solo si siguen siendo los originales ---
    for clave, (viejo, nuevo) in CAMBIOS.items():
        if clave in SIEMPRE:
            conn.execute(sa.update(settings).where(settings.c.clave == clave).values(valor=nuevo))
        else:
            conn.execute(sa.update(settings).where(settings.c.clave == clave, settings.c.valor == viejo).values(valor=nuevo))

    # --- Conocimiento del bot ---
    for (cat, titulo), (viejo, nuevo) in CONOCIMIENTO.items():
        cond = [knowledge.c.categoria == cat, knowledge.c.titulo == titulo]
        if (cat, titulo) not in (('fundador', 'Josias, fundador y CEO'), ('horario', 'Horario de atención')):
            cond.append(knowledge.c.contenido == viejo)
        conn.execute(sa.update(knowledge).where(*cond).values(contenido=nuevo))
    # El bot no promete plazos: se desactiva la entrada vieja (el seed crea "Plazos y fechas de entrega").
    conn.execute(
        sa.update(knowledge).where(knowledge.c.categoria == 'plazos', knowledge.c.titulo == 'Plazos referenciales').values(activo=False)
    )

    # --- Barrido de nombres y frases prohibidas ---
    for tabla, campos in (
        (settings, None), (knowledge, ['titulo', 'contenido']), (services, ['nombre', 'descripcion', 'incluye_basico', 'nota_precio']),
        (posts, ['titulo', 'resumen', 'contenido']),
    ):
        if campos is None:
            for fila in conn.execute(sa.select(settings.c.clave, settings.c.valor)).all():
                if fila[1] and _barrer(fila[1]) != fila[1]:
                    conn.execute(sa.update(settings).where(settings.c.clave == fila[0]).values(valor=_barrer(fila[1])))
        else:
            _barrer_tabla(conn, tabla, campos)

    # --- Disponibilidad: solo si aún no está configurada ---
    if conn.execute(sa.select(sa.func.count()).select_from(availability)).scalar() == 0:
        from datetime import time
        for dia in range(6):
            conn.execute(sa.insert(availability).values(dia_semana=dia, hora_inicio=time(8, 0), hora_fin=time(19, 0), minutos_por_cita=30))


def downgrade() -> None:
    op.drop_index('ix_products_slug', table_name='products')
    op.drop_table('products')
