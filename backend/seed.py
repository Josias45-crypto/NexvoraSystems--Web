"""Carga el conocimiento inicial de Nexvora Systems.

Idempotente: crea lo que falta y NO toca lo que ya existe (respeta ediciones del panel).
Usa --force para sobrescribir los registros existentes con los valores de este archivo.

    python seed.py [--force]
"""

import sys
from datetime import time

from sqlalchemy import select

from app.database import SessionLocal, init_db
from app.models import (
    Availability,
    ComplexityLevel,
    Extra,
    KnowledgeEntry,
    Service,
    Setting,
)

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
}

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
            obj, nuevo = upsert(db, Service, {"slug": slug}, {**data, "activo": True, "orden": orden}, force)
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

        db.commit()
        print(f"Seed OK: {creados} registros nuevos{' (force: existentes sobrescritos)' if force else ''}.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run(force="--force" in sys.argv)
