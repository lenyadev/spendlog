"""add category group

Revision ID: 9eaea729654b
Revises: def2113a5a94
Create Date: 2026-12-11 10:49:36.455540

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9eaea729654b'
down_revision: Union[str, Sequence[str], None] = 'def2113a5a94'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    category_group_enum = sa.Enum('needs', 'wants', 'future', name='categorygroup')
    category_group_enum.create(op.get_bind(), checkfirst=True)
    op.add_column(
        'categories',
        sa.Column(
            'group',
            sa.Enum('needs', 'wants', 'future', name='categorygroup', create_type=False),
            nullable=True,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('categories', 'group')
    category_group_enum = sa.Enum('needs', 'wants', 'future', name='categorygroup')
    category_group_enum.drop(op.get_bind(), checkfirst=True)