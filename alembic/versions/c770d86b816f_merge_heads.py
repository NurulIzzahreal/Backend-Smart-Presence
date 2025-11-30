"""merge heads

Revision ID: c770d86b816f
Revises: 19e926df57ef, 9f833cfa43e1
Create Date: 2025-11-27 23:36:45.757506

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c770d86b816f'
down_revision: Union[str, Sequence[str], None] = ('19e926df57ef', '9f833cfa43e1')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
