"""recursive menu crawl evidence

Revision ID: c2d4418e72ac
Revises: b71a8d419f02
Create Date: 2026-12-29
"""
from alembic import op
import sqlalchemy as sa

revision = "c2d4418e72ac"
down_revision = "b71a8d419f02"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "menu_crawl_states",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("run_id", sa.Integer(), nullable=False),
        sa.Column("state_key", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=256), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("depth", sa.Integer(), nullable=False),
        sa.Column("path_json", sa.Text(), nullable=False),
        sa.Column("snapshot_json", sa.Text(), nullable=False),
        sa.Column("buttons_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("run_id", "state_key", name="uq_menu_crawl_run_state"),
    )
    op.create_index("ix_menu_crawl_states_run", "menu_crawl_states", ["run_id"], unique=False)
    op.create_table(
        "menu_crawl_edges",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("run_id", sa.Integer(), nullable=False),
        sa.Column("from_state_id", sa.Integer(), nullable=False),
        sa.Column("to_state_id", sa.Integer(), nullable=True),
        sa.Column("row_index", sa.Integer(), nullable=False),
        sa.Column("column_index", sa.Integer(), nullable=False),
        sa.Column("label", sa.String(length=256), nullable=False),
        sa.Column("button_type", sa.String(length=32), nullable=False),
        sa.Column("data_ref", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("error_info", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["from_state_id"], ["menu_crawl_states.id"]),
        sa.ForeignKeyConstraint(["run_id"], ["audit_runs.id"]),
        sa.ForeignKeyConstraint(["to_state_id"], ["menu_crawl_states.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_menu_crawl_edges_run", "menu_crawl_edges", ["run_id"], unique=False)


def downgrade():
    op.drop_index("ix_menu_crawl_edges_run", table_name="menu_crawl_edges")
    op.drop_table("menu_crawl_edges")
    op.drop_index("ix_menu_crawl_states_run", table_name="menu_crawl_states")
    op.drop_table("menu_crawl_states")
