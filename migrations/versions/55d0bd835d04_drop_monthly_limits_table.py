"""drop monthly_limits table

Revision ID: 55d0bd835d04
Revises: d143e3219953
Create Date: 2026-12-26 13:31:36.394860

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '55d0bd835d04'
down_revision: Union[str, Sequence[str], None] = 'd143e3219953'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
