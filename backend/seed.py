"""Carga el conocimiento inicial de Nexvora Systems.

Idempotente: crea lo que falta y NO toca lo que ya existe (respeta ediciones del panel).
Usa --force para sobrescribir los registros existentes con los valores de este archivo.

    python seed.py [--force]
"""

import shutil
import sys
from datetime import datetime, time
from pathlib import Path

from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal, init_db
from app.models import (
    Availability,
    ComplexityLevel,
    Extra,
    KnowledgeEntry,
    Media,
    Post,
    Service,
    Setting,
)

LEGACY_IMG = Path(__file__).resolve().parent.parent / "legacy" / "img"

SETTINGS = {
    # Cotización
    "rango_porcentaje": "15",
    "mostrar_igv": "false",
    "precio_lanzamiento_activo": "false",
    "precio_lanzamiento_descuento": "20",
    "precio_lanzamiento_condicion": "Para los 3 primeros clientes a cambio de un testimonio.",
    "openrouter_model": "",
    # Empresa (públicos)
    "empresa_nombre": "Nexvora Systems",
    "empresa_descripcion": "Empresa de software en Huánuco, Perú.",
    "empresa_cobertura": "Pequeños y medianos negocios en Huánuco y Tocache (presencial) y todo el Perú (online).",
    "empresa_enfoque": "Asistentes de IA que atienden, venden y agendan 24/7, automatizaciones y software a medida.",
    "empresa_diferencial": "Soluciones a medida, sin plantillas, con IA integrada y soporte continuo.",
    "empresa_formas_pago": "Yape, Plin y transferencia bancaria",
    # Contacto (públicos)
    "contacto_celular": "929 201 444",
    "contacto_whatsapp": "51929201444",
    "contacto_correo": "nexvorassystems@gmail.com",
    "contacto_ubicacion": "Huánuco, Perú",
    # Horario (públicos)
    "horario_atencion": "Lunes a sábado de 9:00 a 19:00",
    "horario_respuesta": "Respuesta el mismo día hábil",
    # Fundador (públicos)
    "fundador_nombre": "Josias",
    "fundador_cargo": "Fundador y CEO",
    "fundador_bio": (
        "Desarrollador de software autodidacta. Experiencia como técnico de TI y desarrollador de "
        "automatizaciones en una empresa minera, y como programador en Grupo Almerco. Estudia "
        "Ingeniería de Software con IA en SENATI."
    ),
    "fundador_stack": "Python, FastAPI, React, Node.js, integración de IA",
    "fundador_historia": (
        "Josias es desarrollador de software autodidacta. Su camino empezó como técnico de TI y "
        "desarrollador de automatizaciones en una empresa minera.\n\n"
        "Después trabajó como programador en Grupo Almerco y hoy estudia Ingeniería de Software con IA "
        "en SENATI.\n\n"
        "Fundó Nexvora Systems para llevar asistentes de IA, automatizaciones y software a medida a los "
        "pequeños y medianos negocios de Huánuco y de todo el Perú, con trato cercano y precios claros."
    ),
    # --- Textos de la web pública (texto_*) ---
    # Listas: un elemento por línea; los campos de cada elemento se separan con " | ".
    "texto_hero_etiqueta": "Software e inteligencia artificial para negocios del Perú",
    "texto_hero_titulo": "Asistentes de IA que atienden, venden y agendan por ti, 24/7",
    "texto_hero_subtitulo": (
        "Mientras tú te enfocas en tu negocio, tu asistente responde a tus clientes, toma sus datos y "
        "agenda citas, incluso fuera de horario. También automatizamos tus tareas repetitivas y creamos "
        "software a la medida de cómo trabajas."
    ),
    "texto_hero_cta": "Agenda tu diagnóstico gratis",
    "texto_hero_cta_secundario": "Ver servicios",
    "texto_hero_puntos": (
        "Diagnóstico gratis de 20–30 minutos\n"
        "Hecho a medida, sin plantillas\n"
        "Soporte continuo después de la entrega"
    ),
    "texto_hero_chat": (
        "cliente | Hola, ¿atienden hoy? Quiero una cita para el sábado.\n"
        "asistente | ¡Hola! Sí 😊 El sábado tengo libre a las 10:00 y a las 15:30. ¿Cuál te acomoda?\n"
        "cliente | A las 10:00, porfa.\n"
        "asistente | Listo, te agendé el sábado a las 10:00. ¿Me confirmas tu nombre?"
    ),
    "texto_problemas_titulo": "¿Te suena familiar?",
    "texto_problemas_subtitulo": (
        "Los problemas del día a día que le quitan tiempo y ventas a tu negocio, y cómo los resolvemos."
    ),
    "texto_problemas": (
        "Mensajes sin responder | Te escriben de noche o mientras atiendes, y cuando respondes el cliente "
        "ya compró en otro lado. | Un asistente de IA responde al instante, a cualquier hora.\n"
        "Siempre las mismas preguntas | Precios, horarios, ubicación… respondes lo mismo todos los días. "
        "| Tu asistente responde las preguntas frecuentes y tú te dedicas a vender.\n"
        "Citas y pedidos en el cuaderno | Se cruzan horarios y se pierden datos de clientes. "
        "| Agenda y registro automáticos, todo ordenado en un solo lugar.\n"
        "Caja y stock a ojo | No sabes con certeza cuánto vendiste ni qué está por vencer. "
        "| Un sistema de ventas con inventario, alertas y cuadre de caja.\n"
        "Tareas repetitivas | Pasar ventas a Excel, enviar recordatorios, armar reportes… "
        "| Las automatizamos para que recuperes horas cada semana.\n"
        "Sin presencia en internet | Tus clientes te buscan y no te encuentran. "
        "| Una web profesional que muestra tu negocio y lleva a tus clientes a WhatsApp."
    ),
    "texto_servicios_titulo": "Soluciones a la medida de tu negocio",
    "texto_servicios_subtitulo": (
        "Precios claros desde el inicio. Cada servicio parte de una versión básica y le sumas solo lo que "
        "necesitas."
    ),
    "texto_servicios_nota": (
        "Precios referenciales de la versión básica. El precio final y el plazo se confirman en la "
        "reunión de diagnóstico gratis."
    ),
    "texto_servicio_extras_nota": (
        "Los mensajes de la API oficial de WhatsApp (cobro de Meta) se facturan aparte."
    ),
    "texto_servicio_cta_titulo": "¿Este servicio es para tu negocio?",
    "texto_servicio_cta_subtitulo": (
        "Agenda tu diagnóstico gratis: entendemos tu caso y te damos el precio final y el plazo exacto."
    ),
    "texto_proceso_titulo": "Cómo trabajamos",
    "texto_proceso_subtitulo": "Un proceso simple y transparente, de la primera conversación al soporte.",
    "texto_proceso_pasos": (
        "Diagnóstico gratis | Conversamos 20–30 minutos por Google Meet, Zoom o videollamada de WhatsApp "
        "para entender tu negocio y tu problema.\n"
        "Propuesta clara | Te enviamos una propuesta con el precio final y el plazo. Sin sorpresas.\n"
        "Adelanto del 50% | Con el adelanto empezamos a trabajar en tu proyecto.\n"
        "Desarrollo con avances | Te mostramos avances para que opines y ajustemos a tiempo.\n"
        "Entrega y capacitación | Te entregamos la solución funcionando y te enseñamos a usarla.\n"
        "Soporte y mejoras | Seguimos contigo: resolvemos dudas y mejoramos lo que haga falta."
    ),
    "texto_vendemas_etiqueta": "Producto Nexvora",
    "texto_vendemas_titulo": "VendeMas: el sistema de ventas para tu botica o tienda",
    "texto_vendemas_subtitulo": (
        "Registra ventas en segundos, controla tu inventario con alertas de vencimiento y cuadra tu caja "
        "sin estrés. Cada noche recibes el reporte del día en tu WhatsApp."
    ),
    "texto_vendemas_beneficios": (
        "Ventas rápidas | Registra cada venta en segundos con 4 métodos de pago.\n"
        "Inventario bajo control | Alertas de productos por vencer para que no pierdas mercadería.\n"
        "Caja cuadrada | Cuadre de caja diario: sabes cuánto entró y por qué medio.\n"
        "Reporte nocturno | Cada noche te llega el resumen del día por WhatsApp, estés donde estés.\n"
        "Panel de administración | Revisa ventas, productos e historial desde un solo lugar."
    ),
    "texto_vendemas_beneficios_titulo": "Todo lo que necesitas para vender con orden",
    "texto_vendemas_para_quien": "Pensado para boticas y tiendas que quieren vender con orden.",
    "texto_vendemas_cta": "Quiero VendeMas en mi negocio",
    "texto_novedades_titulo": "Novedades",
    "texto_novedades_subtitulo": (
        "Lanzamientos, guías e ideas para hacer crecer tu negocio con tecnología."
    ),
    "texto_cta_titulo": "Agenda tu diagnóstico gratis",
    "texto_cta_subtitulo": (
        "En 20–30 minutos entendemos tu negocio y te decimos con claridad cómo podemos ayudarte y cuánto "
        "costaría. Sin compromiso."
    ),
    "texto_cta_boton": "Agendar por WhatsApp",
    "texto_nosotros_titulo": "Tecnología a la medida de los negocios del Perú",
    "texto_nosotros_intro": (
        "Nexvora Systems es una empresa de software de Huánuco. Creamos asistentes de IA, "
        "automatizaciones y sistemas a medida para pequeños y medianos negocios: atendemos de forma "
        "presencial en Huánuco y Tocache, y online en todo el Perú."
    ),
    "texto_nosotros_valores": (
        "A medida, sin plantillas | Cada solución se diseña según cómo trabaja tu negocio.\n"
        "IA donde suma | Usamos inteligencia artificial donde de verdad ahorra tiempo o genera ventas.\n"
        "Honestidad | Precios claros desde el inicio y sin prometer lo que no podemos cumplir.\n"
        "Soporte continuo | No desaparecemos después de la entrega."
    ),
    "texto_nosotros_valores_titulo": "Cómo trabajamos contigo",
    "texto_contacto_titulo": "Conversemos sobre tu negocio",
    "texto_contacto_subtitulo": (
        "Cuéntanos qué necesitas y te respondemos por WhatsApp. El diagnóstico es gratis y sin compromiso."
    ),
    "texto_whatsapp_mensaje": "Hola Nexvora Systems, quiero agendar mi diagnóstico gratis.",
    "texto_footer": "Asistentes de IA, automatizaciones y software a medida para negocios del Perú.",
    # SEO (title y description por página)
    "texto_seo_titulo_inicio": "Asistentes de IA y software a medida en Huánuco",
    "texto_seo_titulo_vendemas": "VendeMas, sistema de ventas para boticas y tiendas",
    "texto_seo_inicio": (
        "Asistentes de IA que atienden, venden y agendan por ti 24/7, automatizaciones y software a "
        "medida para negocios en Huánuco y todo el Perú. Agenda tu diagnóstico gratis."
    ),
    "texto_seo_servicios": (
        "Bots de IA, automatizaciones, landing pages, webs corporativas y sistemas a medida con precios "
        "claros desde el inicio. Nexvora Systems, Huánuco."
    ),
    "texto_seo_vendemas": (
        "VendeMas, sistema de ventas para boticas y tiendas: inventario con alertas de vencimiento, cuadre "
        "de caja y reporte diario por WhatsApp."
    ),
    "texto_seo_nosotros": (
        "Conoce Nexvora Systems, empresa de software de Huánuco, y a su fundador."
    ),
    "texto_seo_novedades": "Novedades, lanzamientos y guías de Nexvora Systems.",
    "texto_seo_contacto": (
        "Escríbenos por WhatsApp y agenda tu diagnóstico gratis. Nexvora Systems, Huánuco, Perú."
    ),
}

# Plazos referenciales por servicio (editables desde el panel).
PLAZOS = {
    "bot-ia": "2–3 semanas",
    "automatizacion": "1–3 semanas",
    "landing-page": "1–2 semanas",
    "web-corporativa": "2–3 semanas",
    "sistema-a-medida": "4–8+ semanas",
}

# Imágenes reutilizadas de legacy/img → uploads/ (Media). uso "servicio_<slug>" = galería del servicio.
MEDIA = [
    ("VendeMas App.webp", "seed-vendemas-venta.png", "image/png", "servicio_vendemas"),
    ("reportedel dia VendeMasApp.webp", "seed-vendemas-reporte.png", "image/png", "servicio_vendemas"),
]

POSTS = [
    dict(
        slug="lanzamos-nuestra-nueva-web",
        titulo="Lanzamos nuestra nueva web",
        etiqueta="Anuncio",
        fecha=datetime(2026, 12, 20, 9, 0),
        resumen=(
            "Renovamos nexvoraperu.com para que encuentres más rápido lo que necesitas: servicios con "
            "precios claros, nuestro proceso de trabajo y una forma directa de agendar tu diagnóstico gratis."
        ),
        contenido="""Estrenamos web. La construimos con una idea simple: que en pocos minutos sepas **qué hacemos, cuánto cuesta y cómo empezar**.

## Qué vas a encontrar

- **Servicios con precio desde.** Cada servicio muestra qué incluye su versión básica, los extras disponibles y un plazo referencial. Sin "cotiza para conocer el precio".
- **Nuestro proceso, paso a paso.** Desde el diagnóstico gratis hasta el soporte después de la entrega.
- **VendeMas.** Nuestro sistema de ventas para boticas y tiendas tiene ahora su propia página.
- **Novedades.** Aquí publicaremos lanzamientos, guías y consejos prácticos para tu negocio.

## Pensada para tu celular

Sabemos que la mayoría nos visita desde el celular, así que la web está diseñada primero para pantallas pequeñas: carga rápido, se lee fácil y tienes WhatsApp siempre a un toque.

## Lo que viene

Muy pronto vas a poder conversar con un **asistente de IA** directamente en esta web: te ayudará a entender qué solución te conviene, te dará un rango de precio aproximado y te permitirá agendar tu reunión.

¿Tienes una idea o un problema en tu negocio que quieras resolver? **Agenda tu diagnóstico gratis** y conversemos.
""",
    ),
    dict(
        slug="asistentes-de-ia-para-negocios-de-huanuco",
        titulo="Asistentes de IA para negocios de Huánuco: cómo funcionan",
        etiqueta="Guía",
        fecha=datetime(2026, 12, 20, 10, 0),
        resumen=(
            "Qué es un asistente de IA, qué puede hacer por tu negocio en WhatsApp, Telegram o tu web, y "
            "qué necesitas para empezar. Explicado sin tecnicismos."
        ),
        contenido="""Si tienes un negocio en Huánuco, seguro te pasa: los clientes escriben a cualquier hora, preguntan lo mismo una y otra vez, y responder a todos te quita el tiempo que necesitas para atender, vender o descansar. Un **asistente de IA** puede ayudarte con eso.

## ¿Qué es un asistente de IA?

Es un programa que conversa con tus clientes por escrito, en un lenguaje natural, como lo haría una persona de tu equipo. A diferencia de los bots de "marque 1, marque 2", entiende preguntas escritas de muchas formas distintas y responde con la información de **tu** negocio.

## ¿Qué puede hacer por tu negocio?

- **Responder preguntas frecuentes** al instante: precios, horarios, ubicación, formas de pago.
- **Tomar los datos del cliente** (nombre, celular, lo que necesita) para que tú le hagas seguimiento.
- **Agendar citas** según tus horarios disponibles.
- **Atender fuera de horario**, para que ningún mensaje se quede sin respuesta.

## ¿Cómo funciona por dentro?

1. **Le enseñamos tu negocio.** Reunimos la información que tus clientes suelen pedir: servicios, precios, horarios, políticas.
2. **Definimos sus reglas.** Qué puede responder, qué tono usa y cuándo debe derivar la conversación a ti.
3. **Lo conectamos a tu canal.** WhatsApp, Telegram o el chat de tu web.
4. **Lo afinamos con el uso.** Revisamos conversaciones reales y mejoramos sus respuestas.

## ¿Reemplaza a las personas?

No. Se encarga de lo repetitivo para que tú y tu equipo se dediquen a lo que de verdad necesita una persona: cerrar ventas, atender casos especiales y cuidar la relación con tus clientes. Cuando una consulta lo requiere, el asistente la deriva.

## ¿Qué necesitas para empezar?

Solo conocer bien tu negocio, cosa que ya haces. En el **diagnóstico gratis** (20–30 minutos por videollamada) revisamos qué preguntas recibes, por dónde te escriben y qué te gustaría automatizar. Con eso te enviamos una propuesta con precio final y plazo.

¿Quieres ver cómo funcionaría en tu negocio? **Agenda tu diagnóstico gratis.**
""",
    ),
]

SERVICES = [
    dict(
        slug="bot-ia",
        nombre="Bot / Asistente de IA",
        descripcion="Asistente de IA para WhatsApp, Telegram o web que atiende, vende y agenda 24/7.",
        incluye_basico="Responde preguntas frecuentes de tu negocio, toma datos de clientes, 1 canal.",
        precio_unico=2200,
        precio_mensual=490,
        nota_precio="S/2,200 pago único + S/490/mes.",
    ),
    dict(
        slug="automatizacion",
        nombre="Automatización",
        descripcion="Automatiza tareas repetitivas de tu negocio.",
        incluye_basico="1 flujo (recordatorios, reportes o registro de ventas en Excel/Sheets).",
        precio_unico=2400,
        precio_mensual=180,
        nota_precio="S/2,400 pago único + S/180/mes de mantenimiento.",
    ),
    dict(
        slug="landing-page",
        nombre="Landing page",
        descripcion="Página de aterrizaje para captar clientes.",
        incluye_basico="1 página, diseño a medida, botón de WhatsApp, responsive.",
        precio_unico=1200,
        precio_mensual=None,
        nota_precio="S/1,200 pago único.",
    ),
    dict(
        slug="web-corporativa",
        nombre="Web corporativa",
        descripcion="Sitio web profesional para tu empresa.",
        incluye_basico="Hasta 5 secciones.",
        precio_unico=2500,
        precio_mensual=None,
        nota_precio="S/2,500 pago único + S/300/año de hosting y dominio.",
    ),
    dict(
        slug="sistema-a-medida",
        nombre="Sistema a medida",
        descripcion="Software hecho para tu negocio: inventario, personal, citas, ventas, según requerimiento.",
        incluye_basico="Inventario, personal, citas, ventas, según requerimiento.",
        precio_unico=6500,
        precio_mensual=250,
        nota_precio="Desde S/6,500 + S/250/mes de soporte.",
    ),
    dict(
        slug="vendemas",
        nombre="VendeMas (POS para boticas y tiendas)",
        descripcion="Sistema de punto de venta para boticas y tiendas.",
        incluye_basico=(
            "4 métodos de pago, inventario con alertas de vencimiento, cuadre de caja, "
            "reporte nocturno por WhatsApp, panel de administración."
        ),
        precio_unico=1500,
        precio_mensual=119,
        nota_precio="S/1,500 pago único o S/119/mes (modalidades alternativas, no se suman).",
    ),
]

EXTRAS = [
    ("Integración API oficial de WhatsApp", 500),
    ("Pasarela de pagos (Yape/Izipay/Mercado Pago)", 650),
    ("Panel de administración", 1000),
    ("Agenda/citas", 400),
    ("Reportes automáticos", 300),
    ("Capacitación", 200),
]
# VendeMas es un producto cerrado: solo admite el extra "Capacitación".
SERVICIOS_SIN_EXTRAS_SALVO_CAPACITACION = {"vendemas"}

COMPLEXITY = [
    ("Simple", 1.0, "Pocas funciones, sin integraciones."),
    ("Media", 1.35, "Varias funciones o 1 integración."),
    ("Compleja", 1.7, "Varias integraciones, muchos usuarios o lógica especial."),
]

KNOWLEDGE = [
    ("empresa", "Quiénes somos",
     "Nexvora Systems es una empresa de software en Huánuco, Perú. Atiende a pequeños y medianos "
     "negocios en Huánuco y Tocache (presencial) y en todo el Perú (online)."),
    ("empresa", "Enfoque",
     "Asistentes de IA que atienden, venden y agendan 24/7, automatizaciones y software a medida."),
    ("empresa", "Diferencial",
     "Soluciones a medida, sin plantillas, con IA integrada y soporte continuo."),
    ("fundador", "Josias, fundador y CEO",
     "Desarrollador de software autodidacta. Experiencia como técnico de TI y desarrollador de "
     "automatizaciones en una empresa minera, y como programador en Grupo Almerco. Estudia Ingeniería "
     "de Software con IA en SENATI. Stack: Python, FastAPI, React, Node.js, integración de IA."),
    ("contacto", "Datos de contacto",
     "Celular/WhatsApp: 929 201 444 · Correo: nexvorassystems@gmail.com · Huánuco, Perú."),
    ("horario", "Horario de atención",
     "Lunes a sábado de 9:00 a 19:00. Respuesta el mismo día hábil."),
    ("precios", "Cómo se calcula el rango",
     "Precio = (precio base del servicio + suma de extras) × multiplicador de complejidad. Se muestra "
     "un rango de ±15% redondeado a decenas. Es aproximado: el precio final se define en la reunión."),
    ("precios", "Mensajes de la API de WhatsApp",
     "Los mensajes de la API oficial de WhatsApp (cobro de Meta) se facturan aparte."),
    ("precios", "Precio de lanzamiento",
     "Cuando está activo: 20% de descuento para los 3 primeros clientes a cambio de un testimonio."),
    ("proceso", "Proceso de trabajo",
     "1) Reunión de diagnóstico gratis por Google Meet, Zoom o videollamada de WhatsApp (20–30 min). "
     "2) Propuesta con precio final y plazo. 3) Adelanto del 50% para iniciar. 4) Desarrollo con "
     "avances. 5) Entrega + capacitación. 6) Soporte y mejoras."),
    ("plazos", "Plazos referenciales",
     "Landing page: 1–2 semanas · Web corporativa: 2–3 semanas · Bot / Asistente de IA: 2–3 semanas · "
     "Automatización: 1–3 semanas · Sistema a medida: 4–8+ semanas. Son referenciales; el plazo final "
     "se confirma en la propuesta."),
    ("pagos", "Formas de pago", "Yape, Plin y transferencia bancaria."),
    ("comprobante", "Comprobante",
     "El precio final y el tipo de comprobante se confirman en la reunión."),
    ("reglas_bot", "Tono",
     "Español peruano, tuteo, cálido y profesional, mensajes cortos."),
    ("reglas_bot", "Honestidad",
     "Persuasivo pero honesto: nunca inventar funciones, plazos, clientes ni precios fuera de la fórmula."),
    ("reglas_bot", "Flujo de conversación",
     "Saludar → entender el negocio y el problema → explicar cómo Nexvora lo resuelve y el beneficio "
     "(tiempo, ventas, orden) → dar rango aproximado con la fórmula → aclarar que el precio final se "
     "define en la reunión → proponer reunión gratis → pedir nombre, celular, negocio y necesidad "
     "(correo opcional) → ofrecer horarios libres → confirmar cita."),
    ("reglas_bot", "Precios",
     "Nunca dar precio cerrado; siempre un rango aproximado calculado con la fórmula."),
    ("reglas_bot", "Fuera de tema",
     "Si preguntan algo fuera de tema, responder breve y volver al objetivo."),
    ("reglas_bot", "Memoria",
     "La memoria de la conversación dura solo durante la sesión del navegador."),
]

# Lunes (0) a sábado (5), 9:00–19:00, citas de 30 min.
AVAILABILITY = [(d, time(9, 0), time(19, 0), 30) for d in range(6)]


def upsert(db, model, lookup: dict, values: dict, force: bool):
    obj = db.scalars(select(model).filter_by(**lookup)).first()
    if obj is None:
        obj = model(**lookup, **values)
        db.add(obj)
        return obj, True
    if force:
        for k, v in values.items():
            setattr(obj, k, v)
    return obj, False


def run(force: bool = False) -> None:
    init_db()
    db = SessionLocal()
    creados = 0
    try:
        for clave, valor in SETTINGS.items():
            creados += upsert(db, Setting, {"clave": clave}, {"valor": valor}, force)[1]

        servicios = {}
        for orden, data in enumerate(SERVICES, start=1):
            data = dict(data)
            slug = data.pop("slug")
            plazo = PLAZOS.get(slug, "")
            obj, nuevo = upsert(
                db, Service, {"slug": slug}, {**data, "plazo": plazo, "activo": True, "orden": orden}, force
            )
            if not nuevo and not obj.plazo and plazo:
                obj.plazo = plazo  # columna añadida en fase 2: completar si está vacía
            servicios[slug] = obj
            creados += nuevo
        db.flush()

        aplica_general = [s for slug, s in servicios.items() if slug not in SERVICIOS_SIN_EXTRAS_SALVO_CAPACITACION]
        for nombre, precio in EXTRAS:
            obj, nuevo = upsert(db, Extra, {"nombre": nombre}, {"precio": precio}, force)
            if nuevo or force:
                # Capacitación aplica a todos (lista vacía); el resto, a todos menos VendeMas.
                obj.servicios = [] if nombre == "Capacitación" else list(aplica_general)
            creados += nuevo

        for nombre, mult, desc in COMPLEXITY:
            creados += upsert(
                db, ComplexityLevel, {"nombre": nombre}, {"multiplicador": mult, "descripcion": desc}, force
            )[1]

        orden_por_cat: dict[str, int] = {}
        for cat, titulo, contenido in KNOWLEDGE:
            orden_por_cat[cat] = orden_por_cat.get(cat, 0) + 1
            creados += upsert(
                db,
                KnowledgeEntry,
                {"categoria": cat, "titulo": titulo},
                {"contenido": contenido, "activo": True, "orden": orden_por_cat[cat]},
                force,
            )[1]

        for dia, ini, fin, mins in AVAILABILITY:
            creados += upsert(
                db, Availability, {"dia_semana": dia},
                {"hora_inicio": ini, "hora_fin": fin, "minutos_por_cita": mins}, force,
            )[1]

        upload_dir = get_settings().UPLOAD_DIR
        upload_dir.mkdir(parents=True, exist_ok=True)
        for origen, archivo, tipo, uso in MEDIA:
            src, dst = LEGACY_IMG / origen, upload_dir / archivo
            if not dst.exists():
                if not src.exists():
                    continue
                shutil.copyfile(src, dst)
            creados += upsert(db, Media, {"archivo": archivo}, {"tipo": tipo, "uso": uso}, force)[1]

        for data in POSTS:
            data = dict(data)
            slug = data.pop("slug")
            creados += upsert(db, Post, {"slug": slug}, {**data, "publicado": True}, force)[1]

        db.commit()
        print(f"Seed OK: {creados} registros nuevos{' (force: existentes sobrescritos)' if force else ''}.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run(force="--force" in sys.argv)
