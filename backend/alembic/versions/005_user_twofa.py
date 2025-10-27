"""Add 2FA fields to users

Revision ID: 005
Revises: 004
Create Date: 2025-08-17 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('twofa_enabled', sa.Boolean(), server_default=sa.text('false')))
        batch_op.add_column(sa.Column('twofa_secret', sa.String(length=64), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_column('twofa_secret')
        batch_op.drop_column('twofa_enabled')
