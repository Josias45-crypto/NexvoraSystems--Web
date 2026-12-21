"""Fase 4: citas sin fecha (leads del chat "pendiente_agendar")

Revision ID: 0004
Revises: 0003
"""
from alembic import op
import sqlalchemy as sa

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('appointments', schema=None) as batch_op:
        batch_op.alter_column('fecha_hora', existing_type=sa.DateTime(), nullable=True)


def downgrade() -> None:
    op.execute("UPDATE appointments SET fecha_hora = creado WHERE fecha_hora IS NULL")
    with op.batch_alter_table('appointments', schema=None) as batch_op:
        batch_op.alter_column('fecha_hora', existing_type=sa.DateTime(), nullable=False)
