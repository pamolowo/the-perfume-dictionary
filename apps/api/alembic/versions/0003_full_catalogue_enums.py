"""Full catalogue: 'elixir' concentration and 'unordered' note position (expand-only).

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-11

Postgres adds enum values in place; they cannot be used in the transaction that adds them, so this runs outside the
migration transaction. Downgrade leaves the values in place: removing an enum value means rebuilding the type and is
only safe when no row uses it, so it is a manual step (see docs/runbooks if ever needed).
"""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE concentration ADD VALUE IF NOT EXISTS 'elixir' BEFORE 'other'")
        op.execute("ALTER TYPE note_position ADD VALUE IF NOT EXISTS 'unordered'")


def downgrade() -> None:
    pass  # enum values stay; harmless to older code that never writes them
