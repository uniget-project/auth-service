"""roles, profiles, outbox

Revision ID: 64e5883d3781
Revises: d8dcdc2e685b
Create Date: 2026-12-10 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '64e5883d3781'
down_revision: Union[str, Sequence[str], None] = 'd8dcdc2e685b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('role', sa.String(length=16), server_default='applicant', nullable=False))
    op.add_column('users', sa.Column('blocked_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('student_university_id', sa.UUID(), nullable=True))
    op.add_column('users', sa.Column('student_since', sa.DateTime(timezone=True), nullable=True))
    op.execute("UPDATE users SET role = 'admin' WHERE is_staff")
    op.execute("UPDATE users SET blocked_at = now() WHERE NOT is_active")
    op.drop_column('users', 'is_staff')
    op.drop_column('users', 'is_active')

    op.create_table('applicant_profiles',
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('citizenship_country', sa.String(length=2), nullable=True),
    sa.Column('target_degree', sa.String(length=16), nullable=True),
    sa.Column('gpa', sa.Numeric(precision=5, scale=2), nullable=True),
    sa.Column('gpa_scale', sa.Numeric(precision=5, scale=2), nullable=True),
    sa.Column('budget_amount', sa.Numeric(precision=14, scale=2), nullable=True),
    sa.Column('budget_currency', sa.String(length=3), nullable=True),
    sa.Column('interests', postgresql.ARRAY(sa.String(length=32)), server_default='{}', nullable=False),
    sa.Column('languages', postgresql.ARRAY(sa.String(length=2)), server_default='{}', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint('(gpa IS NULL) = (gpa_scale IS NULL) AND gpa <= gpa_scale', name='ck_applicant_profiles_gpa'),
    sa.CheckConstraint('(budget_amount IS NULL) = (budget_currency IS NULL)', name='ck_applicant_profiles_budget'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id')
    )
    op.create_table('exam_results',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('exam', sa.String(length=16), nullable=False),
    sa.Column('subject', sa.String(length=64), nullable=True),
    sa.Column('score', sa.Numeric(precision=6, scale=2), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'exam', 'subject', postgresql_nulls_not_distinct=True)
    )
    op.create_table('outbox',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('event_type', sa.String(length=64), nullable=False),
    sa.Column('payload', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_outbox_unpublished', 'outbox', ['created_at'], unique=False, postgresql_where=sa.text('published_at IS NULL'))


def downgrade() -> None:
    op.drop_index('ix_outbox_unpublished', table_name='outbox', postgresql_where=sa.text('published_at IS NULL'))
    op.drop_table('outbox')
    op.drop_table('exam_results')
    op.drop_table('applicant_profiles')

    op.add_column('users', sa.Column('is_active', sa.Boolean(), server_default=sa.true(), nullable=False))
    op.add_column('users', sa.Column('is_staff', sa.Boolean(), server_default=sa.false(), nullable=False))
    op.execute("UPDATE users SET is_staff = true WHERE role = 'admin'")
    op.execute("UPDATE users SET is_active = false WHERE blocked_at IS NOT NULL")
    op.alter_column('users', 'is_active', server_default=None)
    op.alter_column('users', 'is_staff', server_default=None)
    op.drop_column('users', 'student_since')
    op.drop_column('users', 'student_university_id')
    op.drop_column('users', 'blocked_at')
    op.drop_column('users', 'role')
