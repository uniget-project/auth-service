"""users created index

Revision ID: 3f9c2a71b6d4
Revises: 64e5883d3781
Create Date: 2026-12-10 20:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = '3f9c2a71b6d4'
down_revision: Union[str, Sequence[str], None] = '64e5883d3781'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index('ix_users_created', 'users', ['created_at', 'id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_users_created', table_name='users')
