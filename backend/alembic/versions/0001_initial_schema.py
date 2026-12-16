"""Initial TaxSaathi database schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-16
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("pan_masked", sa.String(length=16), nullable=True),
        sa.Column("employer_name", sa.String(length=255), nullable=True),
        sa.Column("age_category", sa.String(length=32), nullable=True),
        sa.Column("employment_type", sa.String(length=32), nullable=True),
        sa.Column("city_tier", sa.String(length=16), nullable=True),
        sa.Column("financial_year", sa.String(length=16), nullable=True),
        sa.Column("preferred_regime", sa.String(length=16), nullable=True),
        sa.Column("is_demo", sa.Boolean(), nullable=True),
        sa.Column("auto_delete_hours", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "documents",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("document_type", sa.String(length=32), nullable=False),
        sa.Column("file_hash", sa.String(length=64), nullable=False),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False),
        sa.Column("storage_path", sa.String(length=512), nullable=False),
        sa.Column("extraction_method", sa.String(length=32), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=True),
        sa.Column("overall_confidence", sa.Float(), nullable=True),
        sa.Column("raw_text_preview", sa.Text(), nullable=True),
        sa.Column("extracted_fields", sa.JSON(), nullable=True),
        sa.Column("field_confidences", sa.JSON(), nullable=True),
        sa.Column("missing_fields", sa.JSON(), nullable=True),
        sa.Column("validation_issues", sa.JSON(), nullable=True),
        sa.Column("is_duplicate", sa.Boolean(), nullable=True),
        sa.Column("is_synthetic_demo", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "ais_records",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("financial_year", sa.String(length=16), nullable=True),
        sa.Column("source_category", sa.String(length=64), nullable=False),
        sa.Column("payer_name", sa.String(length=255), nullable=False),
        sa.Column("reported_amount", sa.Float(), nullable=True),
        sa.Column("user_declared_amount", sa.Float(), nullable=True),
        sa.Column("tds_reported", sa.Float(), nullable=True),
        sa.Column("tds_claimed", sa.Float(), nullable=True),
        sa.Column("is_synthetic_demo", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "tax_calculation_history",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("financial_year", sa.String(length=16), nullable=False),
        sa.Column("input_payload", sa.JSON(), nullable=False),
        sa.Column("result_payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("tax_calculation_history")
    op.drop_table("ais_records")
    op.drop_table("documents")
    op.drop_table("users")
