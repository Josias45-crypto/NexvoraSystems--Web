"""Fase 2: novedades (posts) y plazo de servicios

Revision ID: 0002
Revises: 0001
"""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('services', schema=None) as batch_op:
        batch_op.add_column(sa.Column('plazo', sa.String(length=100), nullable=False, server_default=''))

    op.create_table('posts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('titulo', sa.String(length=200), nullable=False),
    sa.Column('slug', sa.String(length=200), nullable=False),
    sa.Column('resumen', sa.Text(), nullable=False),
    sa.Column('contenido', sa.Text(), nullable=False),
    sa.Column('imagen_id', sa.Integer(), nullable=True),
    sa.Column('etiqueta', sa.String(length=60), nullable=False),
    sa.Column('publicado', sa.Boolean(), nullable=False),
    sa.Column('fecha', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.ForeignKeyConstraint(['imagen_id'], ['media.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('posts', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_posts_fecha'), ['fecha'], unique=False)
        batch_op.create_index(batch_op.f('ix_posts_publicado'), ['publicado'], unique=False)
        batch_op.create_index(batch_op.f('ix_posts_slug'), ['slug'], unique=True)


def downgrade() -> None:
    op.drop_table('posts')
    with op.batch_alter_table('services', schema=None) as batch_op:
        batch_op.drop_column('plazo')
