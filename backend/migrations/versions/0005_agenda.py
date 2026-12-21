"""Fase 5: agenda (sesión del chat en la cita, un solo "confirmada" por horario)

Revision ID: 0005
Revises: 0004
"""
from alembic import op
import sqlalchemy as sa

revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None

FLUJO_VIEJO = (
    "Saludar → entender el negocio y el problema → explicar cómo Nexvora lo resuelve y el beneficio "
    "(tiempo, ventas, orden) → dar rango aproximado con la fórmula → aclarar que el precio final se "
    "define en la reunión → proponer reunión gratis → pedir nombre, celular, negocio y necesidad "
    "(correo opcional) → ofrecer horarios libres → confirmar cita."
)
FLUJO_NUEVO = (
    "Saludar → entender el negocio y el problema → explicar cómo Nexvora lo resuelve y el beneficio "
    "(tiempo, ventas, orden) → dar rango aproximado con la fórmula → aclarar que el precio final se "
    "define en la reunión → proponer reunión gratis → pedir nombre, celular, negocio y necesidad "
    "(correo opcional) y guardarlos → ofrecer horarios libres reales (solo los que entrega la herramienta) "
    "→ cuando el cliente elija uno, confirmar la cita con fecha y hora."
)


def upgrade() -> None:
    op.add_column('appointments', sa.Column('session_id', sa.String(length=64), nullable=True))
    op.create_index('ix_appointments_session_id', 'appointments', ['session_id'])
    op.create_index(
        'uq_cita_confirmada_fecha', 'appointments', ['fecha_hora'], unique=True,
        sqlite_where=sa.column('estado') == 'confirmada',
    )
    # Regla del bot: si todavía tiene el texto original de la fase 4, se actualiza al flujo con agenda.
    k = sa.table('knowledge_entries', sa.column('categoria'), sa.column('titulo'), sa.column('contenido'))
    op.execute(
        sa.update(k)
        .where(k.c.categoria == 'reglas_bot', k.c.titulo == 'Flujo de conversación', k.c.contenido == FLUJO_VIEJO)
        .values(contenido=FLUJO_NUEVO)
    )


def downgrade() -> None:
    op.drop_index('uq_cita_confirmada_fecha', table_name='appointments')
    op.drop_index('ix_appointments_session_id', table_name='appointments')
    op.drop_column('appointments', 'session_id')
