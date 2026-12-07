
"""add supabase uid to users

Revision ID: cc1ec466d36b
Revises: d4b3b348a08f
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = 'cc1ec466d36b'
down_revision: Union[str, Sequence[str], None] = 'd4b3b348a08f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'users',
        sa.Column(
            'supabase_uid',
            postgresql.UUID(as_uuid=False),
            nullable=True
        )
    )

    op.alter_column(
        'users',
        'hashed_password',
        existing_type=sa.VARCHAR(length=255),
        nullable=True
    )

    op.create_index(
        'ix_users_supabase_uid',
        'users',
        ['supabase_uid'],
        unique=True
    )


def downgrade() -> None:
    op.drop_index(
        'ix_users_supabase_uid',
        table_name='users'
    )

    op.drop_column('users', 'supabase_uid')

    op.alter_column(
        'users',
        'hashed_password',
        existing_type=sa.VARCHAR(length=255),
        nullable=False
    )
