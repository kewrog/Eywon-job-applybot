"""Providers tables

Revision ID: 002
Revises: 001
Create Date: 2025-08-16 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'provider_connections',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('provider_name', sa.String(length=50), nullable=False),
        sa.Column('account_label', sa.String(length=100), nullable=True),
        sa.Column('credentials_ciphertext', sa.Text(), nullable=False),
        sa.Column('credentials_nonce', sa.String(length=64), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_provider_connections_id'), 'provider_connections', ['id'], unique=False)

    op.create_table(
        'provider_policies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('connection_id', sa.Integer(), nullable=False),
        sa.Column('policy_type', sa.String(length=50), nullable=False),
        sa.Column('policy_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['connection_id'], ['provider_connections.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_provider_policies_id'), 'provider_policies', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_provider_policies_id'), table_name='provider_policies')
    op.drop_table('provider_policies')
    op.drop_index(op.f('ix_provider_connections_id'), table_name='provider_connections')
    op.drop_table('provider_connections')
