"""Fase 5.5: textos con cobertura local (Huánuco, Tocache) y nacional

Solo reemplaza un texto si todavía es el valor original del seed (no pisa lo editado en el panel).

Revision ID: 0006
Revises: 0005
"""
from alembic import op
import sqlalchemy as sa

revision = '0006'
down_revision = '0005'
branch_labels = None
depends_on = None

CAMBIOS = {
    'texto_hero_etiqueta': (
        'Software e inteligencia artificial para negocios del Perú',
        'Software e IA para negocios en Huánuco, Tocache y todo el Perú',
    ),
    'texto_footer': (
        'Asistentes de IA, automatizaciones y software a medida para negocios del Perú.',
        'Asistentes de IA, automatizaciones y software a medida. Atendemos presencial en Huánuco y Tocache, y online en todo el Perú.',
    ),
    'texto_seo_titulo_inicio': (
        'Asistentes de IA y software a medida en Huánuco',
        'Desarrollo de software y asistentes de IA en Huánuco y todo el Perú',
    ),
    'texto_seo_inicio': (
        'Asistentes de IA que atienden, venden y agendan por ti 24/7, automatizaciones y software a medida para negocios en Huánuco y todo el Perú. Agenda tu diagnóstico gratis.',
        'Software a medida, bots de WhatsApp y asistentes de IA que atienden y agendan por tu negocio 24/7. Atención presencial en Huánuco y Tocache, y online en todo el Perú. Diagnóstico gratis.',
    ),
    'texto_seo_servicios': (
        'Bots de IA, automatizaciones, landing pages, webs corporativas y sistemas a medida con precios claros desde el inicio. Nexvora Systems, Huánuco.',
        'Bots de IA y WhatsApp, automatizaciones, landing pages, webs corporativas y sistemas a medida con precios claros desde el inicio. Presencial en Huánuco y Tocache; online en todo el Perú.',
    ),
    'texto_seo_nosotros': (
        'Conoce Nexvora Systems, empresa de software de Huánuco, y a su fundador.',
        'Nexvora Systems es una empresa de software de Huánuco: atendemos presencial en Huánuco y Tocache y de forma remota en todo el Perú. Conoce a su fundador.',
    ),
    'texto_seo_contacto': (
        'Escríbenos por WhatsApp y agenda tu diagnóstico gratis. Nexvora Systems, Huánuco, Perú.',
        'Escríbenos por WhatsApp y agenda tu diagnóstico gratis. Nexvora Systems, Huánuco: atención presencial en Huánuco y Tocache, y online en todo el Perú.',
    ),
}

settings = sa.table('settings', sa.column('clave'), sa.column('valor'))


def upgrade() -> None:
    for clave, (viejo, nuevo) in CAMBIOS.items():
        op.execute(sa.update(settings).where(settings.c.clave == clave, settings.c.valor == viejo).values(valor=nuevo))


def downgrade() -> None:
    for clave, (viejo, nuevo) in CAMBIOS.items():
        op.execute(sa.update(settings).where(settings.c.clave == clave, settings.c.valor == nuevo).values(valor=viejo))
