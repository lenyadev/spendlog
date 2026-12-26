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
    op.drop_table("monthly_limits")

def downgrade() -> None:
    op.create_table(
        "monthly_limits",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("month", sa.Date(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_monthly_limits_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_monthly_limits")),
        sa.UniqueConstraint(
            "user_id", "month", name="uq_monthly_limits_user_id_month"
        ),
        sa.CheckConstraint("amount > 0", name="ck_monthly_limits_amount_positive"),
    )
