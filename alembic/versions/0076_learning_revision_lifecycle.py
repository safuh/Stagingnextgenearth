"""Add approved state and curriculum revision audit actions."""

from collections.abc import Sequence

from alembic import op

revision: str = "0076_learning_revision_lifecycle"
down_revision: str | None = "0075_learning_course_revisions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("learning_course_revisions") as batch:
        batch.drop_constraint("ck_learning_course_revision_status", type_="check")
        batch.create_check_constraint(
            "ck_learning_course_revision_status",
            "status IN ('draft', 'in_review', 'approved', 'published', 'superseded')",
        )
    with op.batch_alter_table("organization_audit_events") as batch:
        batch.drop_constraint("ck_organization_audit_event_action", type_="check")
        batch.create_check_constraint(
            "ck_organization_audit_event_action",
            "action IN ('organization.created', 'membership.invited', "
            "'membership.invitation_accepted', "
            "'membership.role_changed', 'membership.roles_changed', 'membership.status_changed', "
            "'organization.ownership_transferred', 'volunteer_application.decided', "
            "'employment_application.decided', 'learning.mentorship.status_changed', "
            "'climate.observation.reviewed', 'research.study.status_changed', "
            "'research.protocol.version_created', 'research.protocol.submitted', "
            "'research.protocol.reviewed', 'research.ethics.review_recorded', "
            "'learning.cohort.created', 'learning.cohort.updated', "
            "'learning.enrollment.cohort_assigned', 'learning.enrollment.cohort_unassigned', "
            "'learning.intervention.created', 'learning.intervention.updated', "
            "'learning.intervention.resolved', 'learning.intervention.cancelled', "
            "'learning.revision.created', 'learning.revision.submitted', "
            "'learning.revision.reviewed', 'learning.revision.published')",
        )


def downgrade() -> None:
    with op.batch_alter_table("organization_audit_events") as batch:
        batch.drop_constraint("ck_organization_audit_event_action", type_="check")
        batch.create_check_constraint(
            "ck_organization_audit_event_action",
            "action IN ('organization.created', 'membership.invited', "
            "'membership.invitation_accepted', "
            "'membership.role_changed', 'membership.roles_changed', 'membership.status_changed', "
            "'organization.ownership_transferred', 'volunteer_application.decided', "
            "'employment_application.decided', 'learning.mentorship.status_changed', "
            "'climate.observation.reviewed', 'research.study.status_changed', "
            "'research.protocol.version_created', 'research.protocol.submitted', "
            "'research.protocol.reviewed', 'research.ethics.review_recorded', "
            "'learning.cohort.created', 'learning.cohort.updated', "
            "'learning.enrollment.cohort_assigned', 'learning.enrollment.cohort_unassigned', "
            "'learning.intervention.created', 'learning.intervention.updated', "
            "'learning.intervention.resolved', 'learning.intervention.cancelled')",
        )
    with op.batch_alter_table("learning_course_revisions") as batch:
        batch.drop_constraint("ck_learning_course_revision_status", type_="check")
        batch.create_check_constraint(
            "ck_learning_course_revision_status",
            "status IN ('draft', 'in_review', 'published', 'superseded')",
        )
