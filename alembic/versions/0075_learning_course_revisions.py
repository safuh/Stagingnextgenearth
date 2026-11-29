"""Add immutable learning course revision snapshots."""

from collections.abc import Sequence
from datetime import date, datetime
from uuid import uuid4

import sqlalchemy as sa
from alembic import op

revision: str = "0075_learning_course_revisions"
down_revision: str | None = "0074_climate_ingestion_queue"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "learning_course_revisions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "course_id",
            sa.String(36),
            sa.ForeignKey("learning_courses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("revision_number", sa.Integer(), nullable=False),
        sa.Column(
            "parent_revision_id",
            sa.String(36),
            sa.ForeignKey("learning_course_revisions.id", ondelete="RESTRICT"),
        ),
        sa.Column("status", sa.String(16), nullable=False, server_default="draft"),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column(
            "created_by",
            sa.String(36),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("reviewed_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("published_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("published_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint(
            "course_id", "revision_number", name="uq_learning_course_revision_number"
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'in_review', 'published', 'superseded')",
            name="ck_learning_course_revision_status",
        ),
    )
    op.create_index(
        "ix_learning_course_revisions_course_status",
        "learning_course_revisions",
        ["course_id", "status"],
    )
    with op.batch_alter_table("learning_enrollments") as batch:
        batch.add_column(sa.Column("revision_id", sa.String(36), nullable=True))
        batch.create_foreign_key(
            "fk_learning_enrollments_revision_id",
            "learning_course_revisions",
            ["revision_id"],
            ["id"],
            ondelete="RESTRICT",
        )

    # Pin existing enrolments to a baseline snapshot before any post-migration edits
    # can occur. Courses without enrolments receive their first snapshot on application.
    connection = op.get_bind()
    metadata = sa.MetaData()
    courses = sa.Table("learning_courses", metadata, autoload_with=connection)
    modules = sa.Table("learning_modules", metadata, autoload_with=connection)
    lessons = sa.Table("learning_lessons", metadata, autoload_with=connection)
    assessments = sa.Table("learning_assessments", metadata, autoload_with=connection)
    resources = sa.Table("learning_resources", metadata, autoload_with=connection)
    enrollments = sa.Table("learning_enrollments", metadata, autoload_with=connection)
    revisions = sa.Table("learning_course_revisions", metadata, autoload_with=connection)

    def _iso(value: object) -> str | None:
        return value.isoformat() if isinstance(value, (date, datetime)) else None

    published_courses = connection.execute(
        sa.select(courses).where(
            courses.c.status == "published",
            sa.select(enrollments.c.id).where(enrollments.c.course_id == courses.c.id).exists(),
        )
    ).mappings()
    for course in published_courses:
        module_items: list[dict[str, object]] = []
        module_rows = connection.execute(
            sa.select(modules)
            .where(modules.c.course_id == course["id"])
            .order_by(modules.c.position)
        ).mappings()
        for module in module_rows:
            lesson_rows = connection.execute(
                sa.select(lessons)
                .where(lessons.c.module_id == module["id"])
                .order_by(lessons.c.position)
            ).mappings()
            module_items.append(
                {
                    "id": module["id"],
                    "title": module["title"],
                    "description": module["description"],
                    "position": module["position"],
                    "lessons": [
                        {
                            "id": lesson["id"],
                            "title": lesson["title"],
                            "content_type": lesson["content_type"],
                            "content": lesson["content"],
                            "resource_url": lesson["resource_url"],
                            "duration_minutes": lesson["duration_minutes"],
                            "position": lesson["position"],
                        }
                        for lesson in lesson_rows
                    ],
                }
            )
        assessment_rows = connection.execute(
            sa.select(assessments)
            .where(assessments.c.course_id == course["id"])
            .order_by(assessments.c.id)
        ).mappings()
        resource_rows = connection.execute(
            sa.select(resources)
            .where(resources.c.course_id == course["id"])
            .order_by(resources.c.id)
        ).mappings()
        snapshot = {
            "schema_version": 1,
            "course": {
                "id": course["id"],
                "organization_id": course["organization_id"],
                "programme_id": course["programme_id"],
                "title": course["title"],
                "slug": course["slug"],
                "description": course["description"],
                "category": course["category"],
                "delivery_mode": course["delivery_mode"],
            },
            "modules": module_items,
            "assessments": [
                {
                    "id": item["id"],
                    "title": item["title"],
                    "assessment_type": item["assessment_type"],
                    "instructions": item["instructions"],
                    "configuration": item["configuration"],
                    "pass_mark": item["pass_mark"],
                    "due_at": _iso(item["due_at"]),
                }
                for item in assessment_rows
            ],
            "resources": [
                {
                    "id": item["id"],
                    "lesson_id": item["lesson_id"],
                    "title": item["title"],
                    "resource_type": item["resource_type"],
                    "description": item["description"],
                    "resource_url": item["resource_url"],
                    "storage_reference": item["storage_reference"],
                }
                for item in resource_rows
            ],
        }
        revision_id = str(uuid4())
        connection.execute(
            revisions.insert().values(
                id=revision_id,
                course_id=course["id"],
                revision_number=1,
                parent_revision_id=None,
                status="published",
                snapshot=snapshot,
                created_by=course["created_by"],
                published_by=course["created_by"],
                published_at=sa.func.now(),
            )
        )
        connection.execute(
            enrollments.update()
            .where(enrollments.c.course_id == course["id"])
            .values(revision_id=revision_id)
        )


def downgrade() -> None:
    with op.batch_alter_table("learning_enrollments") as batch:
        batch.drop_constraint("fk_learning_enrollments_revision_id", type_="foreignkey")
        batch.drop_column("revision_id")
    op.drop_index(
        "ix_learning_course_revisions_course_status", table_name="learning_course_revisions"
    )
    op.drop_table("learning_course_revisions")
