"""restrict order statuses

Revision ID: 8841418a91d4
Revises: 0061edf88525
Create Date: 2026-09-02 11:12:10.287437

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8841418a91d4"
down_revision: Union[str, Sequence[str], None] = "0061edf88525"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TYPE orderstatus RENAME TO orderstatus_old")
    op.execute(
        "CREATE TYPE orderstatus AS ENUM ('new', 'delivering', 'completed', 'cancelled')"
    )
    op.execute(
        """
        ALTER TABLE orders
        ALTER COLUMN status TYPE orderstatus
        USING (
            CASE
                WHEN status::text IN ('accepted', 'pending_payment', 'paid', 'preparing', 'ready', 'delivering')
                    THEN 'delivering'
                WHEN status::text = 'completed'
                    THEN 'completed'
                WHEN status::text = 'cancelled'
                    THEN 'cancelled'
                ELSE 'new'
            END
        )::orderstatus
        """
    )
    op.execute("DROP TYPE orderstatus_old")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TYPE orderstatus RENAME TO orderstatus_new")
    op.execute(
        """
        CREATE TYPE orderstatus AS ENUM (
            'new',
            'accepted',
            'pending_payment',
            'paid',
            'preparing',
            'ready',
            'delivering',
            'completed',
            'cancelled'
        )
        """
    )
    op.execute(
        """
        ALTER TABLE orders
        ALTER COLUMN status TYPE orderstatus
        USING status::text::orderstatus
        """
    )
    op.execute("DROP TYPE orderstatus_new")
