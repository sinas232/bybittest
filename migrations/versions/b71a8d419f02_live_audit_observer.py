"""live audit observer

Revision ID: b71a8d419f02
Revises: a7053bb786c5
Create Date: 2026-12-29
"""
from alembic import op
import sqlalchemy as sa

revision = "b71a8d419f02"
down_revision = "a7053bb786c5"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "audit_targets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("peer_ref", sa.String(length=512), nullable=False),
        sa.Column("peer_id", sa.Integer(), nullable=True),
        sa.Column("title", sa.String(length=256), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("verified_at", sa.DateTime(), nullable=True),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "audit_runs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("run_type", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("target_id", sa.Integer(), nullable=True),
        sa.Column("requested_by", sa.Integer(), nullable=True),
        sa.Column("total_items", sa.Integer(), nullable=False),
        sa.Column("completed_items", sa.Integer(), nullable=False),
        sa.Column("succeeded_items", sa.Integer(), nullable=False),
        sa.Column("failed_items", sa.Integer(), nullable=False),
        sa.Column("skipped_items", sa.Integer(), nullable=False),
        sa.Column("options_json", sa.Text(), nullable=False),
        sa.Column("summary_json", sa.Text(), nullable=False),
        sa.Column("error_info", sa.Text(), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["target_id"], ["audit_targets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_audit_runs_status", "audit_runs", ["status"], unique=False)
    op.create_table(
        "audit_probes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("run_id", sa.Integer(), nullable=False),
        sa.Column("command_id", sa.Integer(), nullable=True),
        sa.Column("command_text", sa.Text(), nullable=False),
        sa.Column("safety_class", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("sent_message_id", sa.Integer(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("response_text", sa.Text(), nullable=False),
        sa.Column("snapshots_json", sa.Text(), nullable=False),
        sa.Column("error_info", sa.Text(), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["command_id"], ["commands.id"]),
        sa.ForeignKeyConstraint(["run_id"], ["audit_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_audit_probes_run", "audit_probes", ["run_id"], unique=False)
    op.create_index("ix_audit_probes_command", "audit_probes", ["command_id"], unique=False)


def downgrade():
    op.drop_index("ix_audit_probes_command", table_name="audit_probes")
    op.drop_index("ix_audit_probes_run", table_name="audit_probes")
    op.drop_table("audit_probes")
    op.drop_index("ix_audit_runs_status", table_name="audit_runs")
    op.drop_table("audit_runs")
    op.drop_table("audit_targets")
