"""add files

Revision ID: ba40911cb2a4
Revises: 622a1ad0508c
Create Date: 2026-12-06 15:51:53.234548

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import CheckConstraint

from src.db.files import FileStatus

# revision identifiers, used by Alembic.
revision: str = 'ba40911cb2a4'
down_revision: Union[str, Sequence[str], None] = '622a1ad0508c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('users', sa.Column('s3_folder', sa.Uuid(), nullable=True))
    op.execute(sa.text("UPDATE users SET s3_folder = gen_random_uuid()"))
    op.alter_column('users', 's3_folder', nullable=False)
    op.create_table(
        'files',
        sa.Column('id', sa.UUID, primary_key=True),
        sa.Column('user_id', sa.Integer),
        sa.Column('file_name', sa.String),
        sa.Column('file_size', sa.Integer, CheckConstraint("file_size > 0")),
        sa.Column('num_parts', sa.Integer, CheckConstraint("num_parts > 0")),
        sa.Column('uploaded_at', sa.Date),
        sa.Column('status', sa.Enum(FileStatus))
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 's3_folder')

    op.drop_table('files')
