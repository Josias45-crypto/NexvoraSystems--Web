""""Qué incluye" reescrito (beneficios) y bot sin datos duplicados

- Productos y servicios: reemplaza cada texto solo si sigue siendo el original del seed.
- Conocimiento del bot: desactiva las entradas que repetían datos que el bot ahora lee de las tablas
  (precios, horario, contacto…) y quita los precios fijos de las de catálogo. Las editadas no se tocan.

Revision ID: 0010
Revises: 0009
"""
import re

from alembic import op
import sqlalchemy as sa

revision = '0010'
down_revision = '0009'
branch_labels = None
depends_on = None

# (slug, columna, original, nuevo)
PRODUCTOS = [('pagina-express',
  'beneficios',
  'Te encuentran y te toman en serio\nTe escriben directo a tu WhatsApp\nSe ve bien en el celular',
  'Te encuentran y te ves serio desde el primer vistazo\n'
  'Tus clientes te escriben directo a tu WhatsApp\n'
  'Todo tu negocio en un enlace: explicas menos y atiendes mejor'),
 ('pagina-express',
  'incluye',
  '1 página con tu logo, colores y textos\n'
  'Botón de WhatsApp\n'
  'Diseño adaptado a celular\n'
  'Entrega lista para publicar',
  '1 página con tu logo y colores: se ve como tu negocio\n'
  'Tus textos e imágenes ordenados para que se entienda qué ofreces\n'
  'Botón de WhatsApp: te escriben con un toque\n'
  'Mapa y horarios: saben dónde y cuándo encontrarte\n'
  'Se ve bien en el celular, donde más te buscan\n'
  'Candado de seguridad (https) al publicarla: da confianza\n'
  'Te ayudamos a publicarla, lista para compartir'),
 ('catalogo-digital',
  'beneficios',
  'Tus productos siempre a un enlace\n'
  'El cliente arma su pedido y te lo envía por WhatsApp\n'
  'Menos preguntas repetidas',
  'Tu vitrina abierta a toda hora, en un solo enlace\n'
  'El pedido te llega claro por WhatsApp\n'
  'Te libras de mandar fotos y precios uno por uno'),
 ('catalogo-digital',
  'incluye',
  'Catálogo con fotos, precios y categorías\n'
  'Botón para pedir por WhatsApp\n'
  'Carga inicial de los productos que nos envíes\n'
  'Diseño adaptado a celular',
  'Catálogo con fotos, precios y categorías: encuentran rápido lo que buscan\n'
  'Botón para pedir por WhatsApp: ves lo que el cliente eligió\n'
  'Tu logo y tus colores: se ve como tu negocio\n'
  'Cargamos los productos que nos envíes: no empiezas de cero\n'
  'Se ve bien en el celular\n'
  'Un enlace para compartir en tus estados y redes\n'
  'Candado de seguridad (https) al publicarlo: da confianza'),
 ('bot-preguntas-frecuentes',
  'beneficios',
  'Respuestas al instante, a cualquier hora\n'
  'Tú te dedicas a vender, no a repetir\n'
  'Ningún cliente se queda sin respuesta',
  'Duermes tranquilo: el bot responde a cualquier hora\n'
  'Te dedicas a vender, no a repetir lo mismo\n'
  'Tus clientes no se quedan esperando'),
 ('bot-preguntas-frecuentes',
  'incluye',
  'Bot con tus preguntas frecuentes (precios, horarios, ubicación)\n'
  'Configurado con la información de tu negocio\n'
  'Aviso para que tú tomes la conversación cuando no sabe responder\n'
  'Pruebas antes de entregarlo',
  'Respuestas a tus preguntas frecuentes (precios, horarios, ubicación)\n'
  'Configurado con la información de tu negocio: responde por ti\n'
  'Atiende de día, de noche y en feriados\n'
  'Te avisa cuando no sabe responder, para que tomes la conversación\n'
  'Lo probamos antes de entregarlo, para que empieces con confianza'),
 ('bot-preguntas-frecuentes',
  'no_incluye',
  'Tomar pedidos o cobrar\n'
  'Agendar citas\n'
  'Integración con la API oficial de WhatsApp (extra de S/400) y sus mensajes (cobro de Meta)',
  'Tomar pedidos o cobrar\n'
  'Agendar citas\n'
  'Integración con la API oficial de WhatsApp (se cotiza como extra) y sus mensajes (cobro de Meta)'),
 ('boticasalud',
  'beneficios',
  'Vendes en segundos con 4 métodos de pago\n'
  'Alertas de productos por vencer\n'
  'Reporte del día en tu WhatsApp cada noche',
  'Vendes en segundos, sin hacer esperar\n'
  'Te enteras a tiempo de lo que está por vencer y no pierdes plata\n'
  'Cada noche sabes cómo te fue, estés donde estés'),
 ('boticasalud',
  'incluye',
  'Registro de ventas\n'
  'Inventario con alertas de vencimiento\n'
  'Cuadre de caja\n'
  'Reporte nocturno por WhatsApp\n'
  'Panel de administración',
  'Registro de ventas con 4 métodos de pago\n'
  'Inventario con alertas de vencimiento: actúas antes de perder mercadería\n'
  'Cuadre de caja: sabes cuánto entró y por qué medio\n'
  'Reporte nocturno por WhatsApp con el resumen del día\n'
  'Panel de administración: ventas, productos e historial en un solo lugar'),
 ('agenda-citas',
  'problema',
  'Anotas las citas en el cuaderno y se te cruzan los horarios.',
  'Las citas en el cuaderno se cruzan, se olvidan y te dejan horas vacías.'),
 ('agenda-citas',
  'beneficios',
  'Tus clientes reservan solos, a cualquier hora\n'
  'Recordatorios para que no falten\n'
  'Tu agenda ordenada en un solo lugar',
  'Te libras de coordinar horarios mensaje por mensaje\n'
  'Recordatorios que ayudan a que no te dejen esperando\n'
  'Cada cita que sí llega ayuda a que el sistema se pague solo'),
 ('agenda-citas',
  'incluye',
  'Agenda con tus horarios y servicios\n'
  'Reserva de citas por tus clientes\n'
  'Recordatorios automáticos (el canal se define en el diagnóstico)\n'
  'Panel para ver y mover citas',
  'Agenda con tus horarios y servicios\n'
  'Tus clientes reservan solos, sin esperar que les respondas\n'
  'Sin cruces: un horario ocupado ya no se ofrece\n'
  'Recordatorios automáticos (el canal se define en el diagnóstico)\n'
  'Panel para ver y mover citas: tu día claro de un vistazo'),
 ('bot-ventas-whatsapp',
  'problema',
  'Pierdes ventas porque no alcanzas a responder todos los mensajes.',
  'Cada mensaje que respondes tarde puede ser una venta que se va.'),
 ('bot-ventas-whatsapp',
  'beneficios',
  'Atiende y vende mientras duermes\nExplica tus productos y precios\nTe deja los datos del cliente listos',
  'Atiende y vende mientras duermes\n'
  'Te ahorra horas de explicar precios y pedir datos\n'
  'Cada venta que ya no se te escapa ayuda a que se pague solo'),
 ('bot-ventas-whatsapp',
  'incluye',
  'Asistente de IA con la información de tu negocio\n'
  'Responde preguntas y explica tus precios\n'
  'Toma los datos del cliente y te avisa\n'
  'Agenda citas según tus horarios\n'
  'Pruebas y ajustes iniciales',
  'Asistente de IA que conoce tu negocio\n'
  'Responde preguntas y explica tus precios al instante\n'
  'Toma los datos del cliente y te avisa: tú cierras la venta\n'
  'Agenda citas según tus horarios\n'
  'Pruebas y ajustes iniciales para que hable como tu negocio'),
 ('bot-ventas-whatsapp',
  'no_incluye',
  'Integración con la API oficial de WhatsApp (extra de S/400) y sus mensajes (cobro de Meta)\n'
  'Cobro dentro del chat\n'
  'Atención de llamadas',
  'Integración con la API oficial de WhatsApp (se cotiza como extra) y sus mensajes (cobro de Meta)\n'
  'Cobro dentro del chat\n'
  'Atención de llamadas'),
 ('inventario-caja',
  'problema',
  'No sabes cuánto vendiste ni qué te queda en stock.',
  'Sin saber cuánto vendiste ni qué te queda, se te va plata sin darte cuenta.'),
 ('inventario-caja',
  'beneficios',
  'Stock siempre al día\nCaja cuadrada al cerrar el día\nReportes para decidir mejor',
  'Cierras el día tranquilo, con las cuentas claras\n'
  'Ahorras las horas de contar y sumar a mano\n'
  'Compras mejor y pierdes menos: con el uso se va pagando solo'),
 ('inventario-caja',
  'incluye',
  'Registro de productos y stock\nRegistro de ventas\nCuadre de caja diario\nReportes de ventas e inventario',
  'Registro de productos y stock: sabes qué tienes sin contar todo\n'
  'Registro de ventas: cada venta queda anotada\n'
  'Cuadre de caja diario: notas los faltantes a tiempo\n'
  'Reportes de ventas e inventario: decides qué reponer con datos'),
 ('auramoda',
  'beneficios',
  'Sabes qué te queda de cada prenda\n'
  'Vendes en segundos con 4 métodos de pago\n'
  'Reporte del día en tu WhatsApp cada noche',
  'Sabes qué te queda sin revisar prenda por prenda\n'
  'Vendes en segundos con 4 métodos de pago\n'
  'Cada noche sabes cómo te fue, estés donde estés'),
 ('auramoda',
  'incluye',
  'Registro de ventas\n'
  'Inventario de ropa y accesorios\n'
  'Cuadre de caja\n'
  'Reporte nocturno por WhatsApp\n'
  'Panel de administración',
  'Registro de ventas con 4 métodos de pago\n'
  'Inventario de ropa y accesorios: compras con más seguridad\n'
  'Cuadre de caja: sabes cuánto entró y por qué medio\n'
  'Reporte nocturno por WhatsApp con el resumen del día\n'
  'Panel de administración: ventas, productos e historial en un solo lugar'),
 ('pedidos-restaurante',
  'problema',
  'Los pedidos se anotan a mano y se confunden entre mesa, cocina y caja.',
  'Los pedidos a mano se confunden entre mesa, cocina y caja: hay demoras, errores y plata perdida.'),
 ('pedidos-restaurante',
  'beneficios',
  'Pedidos claros de la mesa a la cocina\nMenos errores y reclamos\nVentas del día a la vista',
  'Menos carreras y menos estrés en hora punta\n'
  'Menos platos equivocados: ahorras insumos y reclamos\n'
  'Cada error que evitas ayuda a que el sistema se pague solo'),
 ('pedidos-restaurante',
  'incluye',
  'Carta digital con tus platos y precios\n'
  'Registro de pedidos (en mesa y para llevar)\n'
  'Aviso de pedidos para la cocina\n'
  'Cierre de caja del día',
  'Carta digital con tus platos y precios\n'
  'Registro de pedidos en mesa y para llevar\n'
  'Aviso a la cocina: el pedido llega claro, sin papelitos\n'
  'Cierre de caja del día: sabes cuánto vendiste'),
 ('tienda-pasarela-pagos',
  'beneficios',
  'Vendes las 24 horas\nTus clientes pagan en la web\nPedidos ordenados en un panel',
  'Vendes y cobras a cualquier hora, incluso mientras duermes\n'
  'Te ahorras coordinar cada pedido y pago por chat\n'
  'Con cada venta que entra por la web, la tienda se va pagando'),
 ('tienda-pasarela-pagos',
  'incluye',
  'Tienda con catálogo y carrito\n'
  'Pasarela de pagos (Yape, Izipay o Mercado Pago)\n'
  'Panel para gestionar productos y pedidos\n'
  'Diseño adaptado a celular',
  'Tienda con catálogo y carrito: el cliente elige sin tener que escribirte\n'
  'Pasarela de pagos (Yape, Izipay o Mercado Pago): cobras al momento\n'
  'Panel para gestionar tus productos y pedidos\n'
  'Se ve bien en el celular')]

SERVICIOS = [('bot-ia',
  'incluye_basico',
  'Responde preguntas frecuentes de tu negocio, toma datos de clientes, 1 canal.',
  'Respuestas a las preguntas frecuentes de tu negocio a cualquier hora\n'
  'Toma los datos de tus clientes para que no se te escapen\n'
  'Te avisa para que tú cierres la venta\n'
  '1 canal (WhatsApp o tu web)'),
 ('automatizacion',
  'incluye_basico',
  '1 tarea automatizada (por ejemplo recordatorios, reportes o registro de ventas en Excel o Google Sheets).',
  '1 tarea repetitiva que se hace sola (por ejemplo recordatorios, reportes o registro de ventas en Excel o '
  'Google Sheets)\n'
  'Configurada según cómo trabajas\n'
  'Menos tiempo copiando datos y menos errores'),
 ('landing-page',
  'incluye_basico',
  '1 página con diseño a medida, botón de WhatsApp y que se ve bien en celular.',
  '1 página con diseño a medida para tu marca\n'
  'Botón de WhatsApp para que te escriban con un toque\n'
  'Se ve bien en el celular\n'
  'Mapa y horarios para que lleguen sin preguntar\n'
  'Candado de seguridad (https) al publicarla\n'
  'Te ayudamos a publicarla'),
 ('web-corporativa',
  'incluye_basico',
  'Hasta 5 secciones.',
  'Hasta 5 secciones para contar quién eres y qué ofreces\n'
  'Tu logo y tus colores para una imagen seria\n'
  'Botón de WhatsApp y datos de contacto a la mano\n'
  'Se ve bien en el celular\n'
  'Candado de seguridad (https) al publicarla\n'
  'Te ayudamos a publicarla'),
 ('sistema-a-medida',
  'incluye_basico',
  'Inventario, personal, citas, ventas, según requerimiento.',
  'Módulos según requerimiento (inventario, personal, citas o ventas)\n'
  'Todo en un solo lugar para dejar los cuadernos\n'
  'Hecho según cómo trabaja tu negocio'),
 ('boticasalud',
  'incluye_basico',
  '4 métodos de pago, inventario con alertas de vencimiento, cuadre de caja, reporte nocturno por WhatsApp y '
  'un panel para administrar todo.',
  '4 métodos de pago para vender rápido\n'
  'Inventario con alertas de vencimiento para perder menos\n'
  'Cuadre de caja sin estrés\n'
  'Reporte nocturno por WhatsApp para saber cómo te fue\n'
  'Panel para administrar todo')]

# (título, original, nuevo)
CONOCIMIENTO = [('Cómo ofrecer el catálogo',
  'Cada producto tiene precio "desde" de pago único; el precio final se confirma en el diagnóstico gratuito. '
  'Escoge el producto según el problema del cliente. Si el presupuesto es corto, empieza por los de entrada '
  '(desde S/500, S/700 o S/1,000). Cada producto tiene su lista "Incluye" y "No incluye": úsala, no inventes '
  'funciones.',
  'Cada producto tiene precio "desde" de pago único; el precio final se confirma en el diagnóstico gratuito. '
  'Escoge el producto según el problema del cliente. Si el presupuesto es corto, empieza por los de menor '
  'precio. Cada producto tiene su lista "Incluye" y "No incluye": úsala, no inventes funciones.'),
 ('BoticaSalud y AuraModa',
  'El sistema de ventas e inventario tiene dos versiones: BoticaSalud (boticas) y AuraModa (tiendas de ropa '
  'y accesorios). Precio: S/1,200 pago único o S/99/mes (modalidades alternativas, no se suman).',
  'El sistema de ventas e inventario tiene dos versiones: BoticaSalud (boticas) y AuraModa (tiendas de ropa '
  'y accesorios). El precio de cada una está en el catálogo.')]

# (título, original): se desactivan
DUPLICADAS = [('Quiénes somos',
  'Nexvora Systems es una empresa de software en Huánuco, Perú. Desde Huánuco llegamos a todo el Perú con '
  'soluciones para negocios y empresas.'),
 ('Enfoque', 'Asistentes de IA que atienden, venden y agendan 24/7, automatizaciones y software a medida.'),
 ('Diferencial', 'Soluciones a medida, sin plantillas, con IA integrada y soporte continuo.'),
 ('Josias, fundador y CEO',
  'Estudia Ingeniería de Software con Inteligencia Artificial. Ha construido software para el sector minero '
  'y asistentes de IA para negocios y empresas. Se enfoca en entender el problema real de cada cliente antes '
  'de proponer una solución y construye con las herramientas más actuales de software e IA. Stack: Python, '
  'FastAPI, React, Node.js, integración de IA.'),
 ('Datos de contacto', 'Celular/WhatsApp: 929 201 444 · Correo: nexvorassystems@gmail.com · Huánuco, Perú.'),
 ('Horario de atención', 'Lunes a sábado, de 8:00 a 19:00 (hora de Perú). Respuesta el mismo día hábil.'),
 ('Cómo se calcula el rango',
  'Precio = (precio base del servicio + suma de extras) × multiplicador de complejidad. Se muestra un rango '
  'de ±15% redondeado a decenas. Es aproximado: el precio final se define en la reunión.'),
 ('Mensajes de la API de WhatsApp',
  'Los mensajes de la conexión oficial de WhatsApp (cobro de Meta) se facturan aparte.'),
 ('Precio de lanzamiento',
  'Cuando está activo: 20% de descuento para los 3 primeros clientes a cambio de un testimonio.'),
 ('Proceso de trabajo',
  '1) Reunión de diagnóstico gratis por Google Meet, Zoom o videollamada de WhatsApp (20–30 min). 2) '
  'Propuesta con precio final y tiempos acordados. 3) Adelanto del 50% para iniciar. 4) Desarrollo con '
  'avances. 5) Entrega + capacitación. 6) Soporte y mejoras.'),
 ('Formas de pago', 'Yape, Plin y transferencia bancaria.'),
 ('Mantenimiento mensual',
  'Servicio aparte y opcional, con precio propio por producto (figura en el catálogo). Incluye corrección de '
  'errores, mantener la solución al día y soporte por WhatsApp. Las funciones nuevas se cotizan aparte.'),
 ('Asesoría',
  'Servicio aparte y opcional: una sesión por videollamada para resolver dudas, revisar el negocio o decidir '
  'qué automatizar. S/80 por sesión de 1 hora.')]

products = sa.table('products', sa.column('slug'), sa.column('problema'), sa.column('beneficios'),
                    sa.column('incluye'), sa.column('no_incluye'))
services = sa.table('services', sa.column('slug'), sa.column('incluye_basico'))
knowledge = sa.table('knowledge_entries', sa.column('id'), sa.column('titulo'), sa.column('contenido'),
                     sa.column('activo'))


def _es_original(actual, original) -> bool:
    """Coincidencia del texto completo, tolerando diferencias de espacios y saltos de línea."""
    patron = r'\s*' + r'\s+'.join(map(re.escape, original.split())) + r'\s*'
    return re.fullmatch(patron, actual or '') is not None


def upgrade() -> None:
    conn = op.get_bind()
    for tabla, cambios in ((products, PRODUCTOS), (services, SERVICIOS)):
        for slug, col, original, nuevo in cambios:
            actual = conn.execute(sa.select(tabla.c[col]).where(tabla.c.slug == slug)).scalar()
            if _es_original(actual, original):
                conn.execute(sa.update(tabla).where(tabla.c.slug == slug).values({col: nuevo}))

    cambios = [(t, o, {'contenido': n}) for t, o, n in CONOCIMIENTO]
    cambios += [(t, o, {'activo': False}) for t, o in DUPLICADAS]
    for titulo, original, valores in cambios:
        for fila in conn.execute(sa.select(knowledge.c.id, knowledge.c.contenido)
                                 .where(knowledge.c.titulo == titulo)).all():
            if _es_original(fila.contenido, original):
                conn.execute(sa.update(knowledge).where(knowledge.c.id == fila.id).values(**valores))


def downgrade() -> None:
    pass
