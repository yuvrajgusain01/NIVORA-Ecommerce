
"""add order tracking

Revision ID: d4b3b348a08f
Revises: ecbe2f32da17
Create Date: 2026-12-05 15:10:15.973973

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd4b3b348a08f'

down_revision: Union[str, Sequence[str], None] = 'ecbe2f32da17'

branch_labels: Union[str, Sequence[str], None] = None

depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        'orders',
        sa.Column('tracking_number', sa.String(length=100), nullable=True)
    )

    op.add_column(
        'orders',
        sa.Column('courier_name', sa.String(length=100), nullable=True)
    )

    op.add_column(
        'orders',
        sa.Column(
            'expected_delivery_date',
            sa.DateTime(timezone=True),
            nullable=True
        )
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column('orders', 'expected_delivery_date')
    op.drop_column('orders', 'courier_name')
    op.drop_column('orders', 'tracking_number')
