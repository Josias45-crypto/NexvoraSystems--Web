"""Galería de BoticaSalud: se retiran las capturas antiguas del seed (VendeMás)

Solo toca las dos imágenes sembradas (seed-vendemas-*) y solo si siguen con uso `servicio_boticasalud`;
pasan a uso `archivo_boticasalud` (el archivo no se borra). Lo subido desde el panel no se toca.

Revision ID: 0008
Revises: 0007
"""
from alembic import op
import sqlalchemy as sa

revision = '0008'
down_revision = '0007'
branch_labels = None
depends_on = None


def upgrade() -> None:
    media = sa.table('media', sa.column('archivo', sa.String), sa.column('uso', sa.String))
    op.get_bind().execute(
        sa.update(media)
        .where(media.c.archivo.in_(['seed-vendemas-venta.png', 'seed-vendemas-reporte.png']),
               media.c.uso == 'servicio_boticasalud')
        .values(uso='archivo_boticasalud')
    )


def downgrade() -> None:
    pass
