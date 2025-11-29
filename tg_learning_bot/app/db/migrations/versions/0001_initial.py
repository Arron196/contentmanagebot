"""初始建表"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("is_default", sa.Boolean(), server_default="false", nullable=False),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tg_user_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(length=255)),
        sa.Column("first_name", sa.String(length=255), nullable=False),
        sa.Column("last_name", sa.String(length=255)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tg_user_id"),
    )

    op.create_table(
        "series",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id")),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("is_active", sa.Boolean(), server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "contents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id")),
        sa.Column("series_id", sa.Integer(), sa.ForeignKey("series.id")),
        sa.Column("index", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("body_text", sa.Text()),
        sa.Column("tg_file_id", sa.String(length=255)),
        sa.Column("content_type", sa.Enum("text", "file", "mixed", name="contenttype"), server_default="text"),
        sa.Column("allow_forward", sa.Boolean(), server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("project_id", "series_id", "index", name="uix_content_series_index"),
    )

    op.create_table(
        "subscriptionplans",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id")),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("duration_days", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("is_active", sa.Boolean(), server_default="true"),
    )

    op.create_table(
        "subscribers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id")),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("plan_id", sa.Integer(), sa.ForeignKey("subscriptionplans.id")),
        sa.Column("expire_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.Enum("active", "expired", name="subscriptionstatus"), server_default="active"),
        sa.UniqueConstraint("project_id", "user_id", name="uix_subscribers_project_user"),
    )

    op.create_table(
        "redemptioncodes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id")),
        sa.Column("code", sa.String(length=255), nullable=False, unique=True),
        sa.Column("plan_id", sa.Integer(), sa.ForeignKey("subscriptionplans.id")),
        sa.Column("duration_days", sa.Integer()),
        sa.Column("max_uses", sa.Integer(), server_default="1"),
        sa.Column("used_count", sa.Integer(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("metadata", postgresql.JSONB()),
        sa.CheckConstraint("max_uses > 0", name="ck_redemption_max_uses_positive"),
    )

    op.create_table(
        "redemptionusages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code_id", sa.Integer(), sa.ForeignKey("redemptioncodes.id")),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("used_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("code_id", "user_id", name="uix_code_user_once"),
    )

    op.create_table(
        "userprogress",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id")),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("content_id", sa.Integer(), sa.ForeignKey("contents.id")),
        sa.Column("status", sa.Enum("unread", "read", name="progressstatus"), server_default="read"),
        sa.Column("last_opened_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("project_id", "user_id", "content_id", name="uix_progress_unique"),
    )


def downgrade() -> None:
    op.drop_table("userprogress")
    op.drop_table("redemptionusages")
    op.drop_table("redemptioncodes")
    op.drop_table("subscribers")
    op.drop_table("subscriptionplans")
    op.drop_table("contents")
    op.drop_table("series")
    op.drop_table("users")
    op.drop_table("projects")
