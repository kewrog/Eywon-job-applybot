"""Add provider fields to subscriptions

Revision ID: 004
Revises: 003
Create Date: 2025-08-17 00:10:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('subscriptions') as batch_op:
        batch_op.add_column(sa.Column('provider', sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column('provider_customer_id', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('provider_subscription_id', sa.String(length=255), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('subscriptions') as batch_op:
        batch_op.drop_column('provider_subscription_id')
        batch_op.drop_column('provider_customer_id')
        batch_op.drop_column('provider')
