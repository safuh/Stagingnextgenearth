"""End-to-end tests for invitation-first identity onboarding and account recovery."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine

from stagingnextgenearth.app import create_app
from stagingnextgenearth.core.config import Environment, Settings
from stagingnextgenearth.core.database import Base


class FakeEmailSender:
    def __init__(self) -> None:
        self.messages: list[tuple[str, str, str, str]] = []

    async def send(self, recipient: str, subject: str, text_body: str, html_body: str) -> None:
        self.messages.append((recipient, subject, text_body, html_body))

    def token(self, index: int = -1) -> str:
        body = self.messages[index][2]
        link = next(line for line in body.splitlines() if "#token=" in line)
        return link.rsplit("#token=", 1)[1]


@pytest.fixture
async def identity_client(tmp_path: Path):
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'identity-onboarding.db'}"
    engine = create_async_engine(database_url)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    settings = Settings(
        environment=Environment.TEST,
        database_url=database_url,
        jwt_secret_key="identity-test-signing-secret-at-least-32-chars",
        public_base_url="https://nextgen.example.test",
    )
    app = create_app(settings)
    sender = FakeEmailSender()
    app.state.email_sender = sender
    with TestClient(app) as client:
        yield client, sender, tmp_path / "identity-onboarding.db"
    await engine.dispose()


def register_admin(client: TestClient, email: str = "admin@example.test") -> tuple[str, str]:
    registered = client.post(
        "/api/auth/register",
        json={"identifier": email, "password": "correct horse battery staple"},
    )
    assert registered.status_code == 201
    login = client.post(
        "/api/auth/login",
        json={"identifier": email, "password": "correct horse battery staple"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    created = client.post(
        "/api/organizations",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "NextGen Test Organisation", "slug": "nextgen-test-org"},
    )
    assert created.status_code == 201
    return token, created.json()["id"]


def test_invitation_creates_new_verified_account_and_only_assigned_roles(identity_client) -> None:
    client, sender, _engine = identity_client
    admin_token, organization_id = register_admin(client)
    response = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "Learner@Example.test", "roles": ["learner", "researcher"]},
    )
    assert response.status_code == 201, response.text
    invitation = response.json()
    assert invitation["status"] == "delivered"
    assert invitation["invitation_url"] is None
    assert sender.messages[-1][0] == "learner@example.test"
    raw_token = sender.token()

    accepted = client.post(
        "/api/auth/invitations/accept",
        json={"token": raw_token, "password": "a-long-new-password-2026"},
    )
    assert accepted.status_code == 200, accepted.text
    access_token = accepted.json()["access_token"]
    context = client.get("/api/auth/context", headers={"Authorization": f"Bearer {access_token}"})
    assert context.status_code == 200
    assert context.json()["memberships"][0]["roles"] == ["learner", "researcher"]

    replay = client.post(
        "/api/auth/invitations/accept",
        json={"token": raw_token, "password": "a-long-new-password-2026"},
    )
    assert replay.status_code == 400


def test_invitation_token_is_hashed_and_revocation_prevents_acceptance(identity_client) -> None:
    client, sender, database_path = identity_client
    admin_token, organization_id = register_admin(client, "owner2@example.test")
    response = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "invitee@example.test", "roles": ["employee"]},
    )
    assert response.status_code == 201
    raw_token = sender.token()
    invitation_id = response.json()["id"]

    import sqlite3

    with sqlite3.connect(database_path) as connection:
        stored_hash = connection.execute(
            "SELECT token_hash FROM identity_action_tokens WHERE id = ?",
            (invitation_id,),
        ).fetchone()[0]
    assert stored_hash != raw_token

    revoked = client.delete(
        f"/api/organizations/{organization_id}/onboarding-invitations/{invitation_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert revoked.status_code == 204
    accepted = client.post(
        "/api/auth/invitations/accept",
        json={"token": raw_token, "password": "a-long-new-password-2026"},
    )
    assert accepted.status_code == 400


def test_password_reset_is_non_enumerating_and_revokes_old_sessions(identity_client) -> None:
    client, sender, _engine = identity_client
    registered = client.post(
        "/api/auth/register",
        json={"identifier": "reset@example.test", "password": "correct horse battery staple"},
    )
    assert registered.status_code == 201
    login = client.post(
        "/api/auth/login",
        json={"identifier": "reset@example.test", "password": "correct horse battery staple"},
    )
    refresh_token = login.json()["refresh_token"]

    missing = client.post(
        "/api/auth/password-reset/request", json={"email": "missing@example.test"}
    )
    existing = client.post("/api/auth/password-reset/request", json={"email": "reset@example.test"})
    assert missing.status_code == existing.status_code == 202
    assert missing.json() == existing.json()
    raw_token = sender.token()
    reset = client.post(
        "/api/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "a-new-password-that-is-long"},
    )
    assert reset.status_code == 200
    replay = client.post(
        "/api/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "another-new-password-long"},
    )
    assert replay.status_code == 400
    refresh = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh.status_code == 401


def test_invitation_cannot_be_created_by_non_admin(identity_client) -> None:
    client, _sender, _engine = identity_client
    owner_token, organization_id = register_admin(client, "owner3@example.test")
    member_registration = client.post(
        "/api/auth/register",
        json={"identifier": "member@example.test", "password": "correct horse battery staple"},
    )
    assert member_registration.status_code == 201
    member_login = client.post(
        "/api/auth/login",
        json={"identifier": "member@example.test", "password": "correct horse battery staple"},
    )
    member_token = member_login.json()["access_token"]
    invited = client.post(
        f"/api/organizations/{organization_id}/memberships",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"identifier": "member@example.test", "role": "employee"},
    )
    assert invited.status_code == 201
    accepted = client.post(
        f"/api/organizations/{organization_id}/memberships/{invited.json()['id']}/accept",
        headers={"Authorization": f"Bearer {member_token}"},
    )
    assert accepted.status_code == 200
    response = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers={"Authorization": f"Bearer {member_token}"},
        json={"email": "another@example.test", "roles": ["learner"]},
    )
    assert response.status_code == 403


def test_email_verification_and_change_revoke_sessions(identity_client) -> None:
    client, sender, _database_path = identity_client
    email = "identity-change@example.test"
    password = "correct horse battery staple"
    assert (
        client.post(
            "/api/auth/register", json={"identifier": email, "password": password}
        ).status_code
        == 201
    )
    login = client.post("/api/auth/login", json={"identifier": email, "password": password})
    access = login.json()["access_token"]
    refresh = login.json()["refresh_token"]
    headers = {"Authorization": f"Bearer {access}"}
    requested = client.post("/api/auth/email-verification/request", headers=headers)
    assert requested.status_code == 202
    verification_token = sender.token()
    assert (
        client.post(
            "/api/auth/email-verification/confirm", json={"token": verification_token}
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/auth/email-verification/confirm", json={"token": verification_token}
        ).status_code
        == 400
    )
    changed = client.post(
        "/api/auth/email-change/request",
        headers=headers,
        json={"new_email": "updated-identity@example.test", "current_password": password},
    )
    assert changed.status_code == 202
    assert (
        client.post("/api/auth/email-change/confirm", json={"token": sender.token()}).status_code
        == 200
    )
    assert client.post("/api/auth/refresh", json={"refresh_token": refresh}).status_code == 401
    assert (
        client.post(
            "/api/auth/login",
            json={"identifier": "updated-identity@example.test", "password": password},
        ).status_code
        == 200
    )


def test_google_oidc_is_fail_closed_when_not_configured(identity_client) -> None:
    client, _sender, _database_path = identity_client
    assert client.get("/api/auth/google/start").status_code == 503


def test_learner_invitation_enrols_in_the_selected_published_course(identity_client) -> None:
    client, sender, database_path = identity_client
    admin_token, organization_id = register_admin(client, "course-owner@example.test")
    headers = {"Authorization": f"Bearer {admin_token}"}
    course = client.post(
        f"/api/organizations/{organization_id}/learning/courses",
        headers=headers,
        json={
            "title": "Climate Foundations",
            "slug": "climate-foundations",
            "description": "A published learner demonstration course.",
        },
    )
    assert course.status_code == 201, course.text
    course_id = course.json()["id"]
    module = client.post(
        f"/api/organizations/{organization_id}/learning/courses/{course_id}/modules",
        headers=headers,
        json={"title": "Climate basics", "position": 1},
    )
    assert module.status_code == 201, module.text
    lesson = client.post(
        f"/api/organizations/{organization_id}/learning/modules/{module.json()['id']}/lessons",
        headers=headers,
        json={
            "title": "Climate systems",
            "content_type": "text",
            "content": "Climate learning content.",
            "position": 1,
        },
    )
    assert lesson.status_code == 201, lesson.text
    published = client.post(
        f"/api/organizations/{organization_id}/learning/courses/{course_id}/publish",
        headers=headers,
    )
    assert published.status_code == 200

    learner_email = "scoped-learner@example.test"
    learner_password = "correct horse battery staple"
    registered = client.post(
        "/api/auth/register",
        json={"identifier": learner_email, "password": learner_password},
    )
    assert registered.status_code == 201
    learner_login = client.post(
        "/api/auth/login",
        json={"identifier": learner_email, "password": learner_password},
    )
    assert learner_login.status_code == 200
    applied = client.post(
        f"/api/organizations/{organization_id}/learning/courses/{course_id}/enrollments",
        headers={"Authorization": f"Bearer {learner_login.json()['access_token']}"},
    )
    assert applied.status_code == 201
    assert applied.json()["status"] == "applied"

    invited = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={"email": learner_email, "roles": ["learner"], "course_id": course_id},
    )
    assert invited.status_code == 201, invited.text
    accepted = client.post(
        "/api/auth/invitations/accept",
        json={"token": sender.token(), "password": learner_password},
    )
    assert accepted.status_code == 200, accepted.text

    import sqlite3

    with sqlite3.connect(database_path) as connection:
        enrollments = connection.execute(
            "SELECT status, progress_percent FROM learning_enrollments WHERE course_id = ?",
            (course_id,),
        ).fetchall()
    assert enrollments == [("approved", 0)]


def test_funder_is_a_distinct_invitable_role(identity_client) -> None:
    client, sender, _database_path = identity_client
    admin_token, organization_id = register_admin(client, "funder-owner@example.test")
    headers = {"Authorization": f"Bearer {admin_token}"}
    unlinked_invitation = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={"email": "funder-contact@example.test", "roles": ["funder"]},
    )
    assert unlinked_invitation.status_code == 422

    partner = client.post(
        f"/api/organizations/{organization_id}/partners",
        headers=headers,
        json={"name": "Regional Climate Fund", "partner_type": "funder"},
    )
    assert partner.status_code == 201, partner.text
    partner_id = partner.json()["id"]
    verified = client.patch(
        f"/api/organizations/{organization_id}/partners/{partner_id}",
        headers=headers,
        json={"verification_state": "verified", "relationship_status": "active"},
    )
    assert verified.status_code == 200
    contact = client.post(
        f"/api/organizations/{organization_id}/partners/{partner_id}/contacts",
        headers=headers,
        json={"full_name": "Funder Representative", "email": "funder-contact@example.test"},
    )
    assert contact.status_code == 201, contact.text
    consented = client.patch(
        f"/api/organizations/{organization_id}/partners/{partner_id}/contacts/{contact.json()['id']}",
        headers=headers,
        json={"contact_permission": True},
    )
    assert consented.status_code == 200
    invitation = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={
            "email": "funder-contact@example.test",
            "roles": ["funder"],
            "partner_id": partner_id,
        },
    )
    assert invitation.status_code == 201, invitation.text
    accepted = client.post(
        "/api/auth/invitations/accept",
        json={"token": sender.token(), "password": "a-long-funder-password-2026"},
    )
    assert accepted.status_code == 200, accepted.text
    context = client.get(
        "/api/auth/context",
        headers={"Authorization": f"Bearer {accepted.json()['access_token']}"},
    )
    assert context.status_code == 200
    assert context.json()["memberships"][0]["roles"] == ["funder"]

    admin_invitation = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "additional-admin@example.test", "roles": ["admin"]},
    )
    assert admin_invitation.status_code == 201, admin_invitation.text
    admin_acceptance = client.post(
        "/api/auth/invitations/accept",
        json={"token": sender.token(), "password": "correct horse battery staple"},
    )
    assert admin_acceptance.status_code == 200, admin_acceptance.text
    admin_context = client.get(
        "/api/auth/context",
        headers={"Authorization": f"Bearer {admin_acceptance.json()['access_token']}"},
    )
    assert admin_context.status_code == 200
    assert admin_context.json()["memberships"][0]["roles"] == ["admin"]


def test_partner_and_funder_invitations_are_bound_to_verified_partner_records(
    identity_client,
) -> None:
    client, sender, _database_path = identity_client
    admin_token, organization_id = register_admin(client, "partner-owner@example.test")
    headers = {"Authorization": f"Bearer {admin_token}"}

    partner = client.post(
        f"/api/organizations/{organization_id}/partners",
        headers=headers,
        json={"name": "Regional Research University", "partner_type": "university"},
    )
    assert partner.status_code == 201, partner.text
    partner_id = partner.json()["id"]
    verified = client.patch(
        f"/api/organizations/{organization_id}/partners/{partner_id}",
        headers=headers,
        json={"verification_state": "verified", "relationship_status": "active"},
    )
    assert verified.status_code == 200
    partner_contact = client.post(
        f"/api/organizations/{organization_id}/partners/{partner_id}/contacts",
        headers=headers,
        json={
            "full_name": "Partner Representative",
            "email": "partner-representative@example.test",
        },
    )
    assert partner_contact.status_code == 201, partner_contact.text
    assert (
        client.patch(
            f"/api/organizations/{organization_id}/partners/{partner_id}/contacts/{partner_contact.json()['id']}",
            headers=headers,
            json={"contact_permission": True},
        ).status_code
        == 200
    )

    invitation = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={
            "email": "partner-representative@example.test",
            "roles": ["institutional_partner"],
            "partner_id": partner_id,
        },
    )
    assert invitation.status_code == 201, invitation.text
    accepted = client.post(
        "/api/auth/invitations/accept",
        json={"token": sender.token(), "password": "a-long-partner-password-2026"},
    )
    assert accepted.status_code == 200, accepted.text
    partner_context = client.get(
        "/api/auth/context",
        headers={"Authorization": f"Bearer {accepted.json()['access_token']}"},
    )
    assert partner_context.status_code == 200
    assert partner_context.json()["memberships"][0]["roles"] == ["institutional_partner"]
    grants = client.get(
        f"/api/organizations/{organization_id}/partners/{partner_id}/memberships",
        headers=headers,
    )
    assert grants.status_code == 200
    assert grants.json()[0]["identifier"] == "partner-representative@example.test"
    assert grants.json()[0]["status"] == "active"

    withdrawn_contact = client.post(
        f"/api/organizations/{organization_id}/partners/{partner_id}/contacts",
        headers=headers,
        json={"full_name": "Former Representative", "email": "former-partner@example.test"},
    )
    assert withdrawn_contact.status_code == 201
    withdrawn_contact_id = withdrawn_contact.json()["id"]
    assert (
        client.patch(
            f"/api/organizations/{organization_id}/partners/{partner_id}/contacts/{withdrawn_contact_id}",
            headers=headers,
            json={"contact_permission": True},
        ).status_code
        == 200
    )
    withdrawn_invitation = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={
            "email": "former-partner@example.test",
            "roles": ["institutional_partner"],
            "partner_id": partner_id,
        },
    )
    assert withdrawn_invitation.status_code == 201
    withdrawn_token = sender.token()
    assert (
        client.patch(
            f"/api/organizations/{organization_id}/partners/{partner_id}/contacts/{withdrawn_contact_id}",
            headers=headers,
            json={"contact_permission": False},
        ).status_code
        == 200
    )
    withdrawn_acceptance = client.post(
        "/api/auth/invitations/accept",
        json={"token": withdrawn_token, "password": "a-long-partner-password-2026"},
    )
    assert withdrawn_acceptance.status_code == 409

    funder = client.post(
        f"/api/organizations/{organization_id}/partners",
        headers=headers,
        json={"name": "Regional Climate Fund", "partner_type": "funder"},
    )
    assert funder.status_code == 201
    funder_id = funder.json()["id"]
    assert (
        client.patch(
            f"/api/organizations/{organization_id}/partners/{funder_id}",
            headers=headers,
            json={"verification_state": "verified", "relationship_status": "active"},
        ).status_code
        == 200
    )
    funder_contact = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/contacts",
        headers=headers,
        json={"full_name": "Funder Representative", "email": "funder-representative@example.test"},
    )
    assert funder_contact.status_code == 201, funder_contact.text
    assert (
        client.patch(
            f"/api/organizations/{organization_id}/partners/{funder_id}/contacts/{funder_contact.json()['id']}",
            headers=headers,
            json={"contact_permission": True},
        ).status_code
        == 200
    )
    funder_invitation = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={
            "email": "funder-representative@example.test",
            "roles": ["funder"],
            "partner_id": funder_id,
        },
    )
    assert funder_invitation.status_code == 201, funder_invitation.text
    funder_acceptance = client.post(
        "/api/auth/invitations/accept",
        json={"token": sender.token(), "password": "a-long-funder-password-2026"},
    )
    assert funder_acceptance.status_code == 200, funder_acceptance.text
    funder_headers = {"Authorization": f"Bearer {funder_acceptance.json()['access_token']}"}
    funding_base = f"/api/organizations/{organization_id}/funding"
    award = client.post(
        f"{funding_base}/awards",
        headers=headers,
        json={
            "title": "Regional Climate Evidence Grant",
            "donor_name": "Regional Climate Fund",
            "partner_id": funder_id,
            "award_amount": "100000.00",
            "currency": "KES",
            "status": "active",
        },
    )
    assert award.status_code == 201, award.text
    programme = client.post(
        f"/api/organizations/{organization_id}/programmes",
        headers=headers,
        json={"title": "Regional Climate Evidence Programme", "slug": "regional-climate-evidence"},
    )
    assert programme.status_code == 201, programme.text
    budget_line = client.post(
        f"{funding_base}/awards/{award.json()['id']}/budget-lines",
        headers=headers,
        json={
            "name": "Climate data collection",
            "budget_amount": "60000.00",
            "programme_id": programme.json()["id"],
        },
    )
    assert budget_line.status_code == 201, budget_line.text
    deliverable = client.post(
        f"/api/organizations/{organization_id}/programmes/{programme.json()['id']}/deliverables",
        headers=headers,
        json={"title": "Quarterly climate evidence report", "due_date": "2027-03-31"},
    )
    assert deliverable.status_code == 201, deliverable.text
    for entry_type, amount in (
        ("pledge", "75000.00"),
        ("commitment", "50000.00"),
        ("expenditure", "10000.00"),
    ):
        entry = client.post(
            f"{funding_base}/awards/{award.json()['id']}/ledger",
            headers=headers,
            json={
                "entry_type": entry_type,
                "amount": amount,
                "occurred_on": "2026-11-28",
                "description": f"Illustrative {entry_type} record",
                **(
                    {"budget_line_id": budget_line.json()["id"]}
                    if entry_type == "expenditure"
                    else {}
                ),
            },
        )
        assert entry.status_code == 201, entry.text
    funder_report = client.get(f"{funding_base}/partner-report", headers=funder_headers)
    assert funder_report.status_code == 200, funder_report.text
    assert len(funder_report.json()) == 1
    funder_award = funder_report.json()[0]["awards"][0]
    assert funder_report.json()[0]["partner_name"] == "Regional Climate Fund"
    assert funder_award["award_amount"] == "100000.00"
    assert funder_award["pledged_amount"] == "75000.00"
    assert funder_award["committed_amount"] == "50000.00"
    assert funder_award["expenditure_amount"] == "10000.00"
    assert funder_award["budget_lines"][0]["remaining_amount"] == "50000.00"
    assert funder_award["deliverables"][0]["title"] == "Quarterly climate evidence report"
    assert funder_award["deliverables"][0]["status"] == "planned"
    assert "evidence_url" not in funder_award["deliverables"][0]
    funder_csv = client.get(f"{funding_base}/partner-report.csv", headers=funder_headers)
    assert funder_csv.status_code == 200, funder_csv.text
    assert "text/csv" in funder_csv.headers["content-type"]
    assert "Regional Climate Fund" in funder_csv.text
    assert "Quarterly climate evidence report" in funder_csv.text
    assert "private/partners/" not in funder_csv.text
    assert "private, no-store" in funder_csv.headers["cache-control"]
    assert (
        client.get(
            f"{funding_base}/partner-report",
            headers={"Authorization": f"Bearer {accepted.json()['access_token']}"},
        ).status_code
        == 403
    )

    due_diligence = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence",
        headers=headers,
        json={
            "review_type": "financial_controls",
            "status": "pending",
            "findings": "Financial control checks are in review for the demonstration partner.",
            "evidence_reference": "private/partners/regional-climate-fund/financial-review.pdf",
        },
    )
    assert due_diligence.status_code == 201, due_diligence.text
    assert due_diligence.json()["reviewed_at"] is None
    completed_review = client.patch(
        f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence/{due_diligence.json()['id']}",
        headers=headers,
        json={
            "status": "passed",
            "findings": "Financial control checks passed.",
            "next_review_at": "2027-11-28T00:00:00Z",
        },
    )
    assert completed_review.status_code == 200, completed_review.text
    assert completed_review.json()["reviewed_at"] is not None
    diligence_list = client.get(
        f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence",
        headers=headers,
    )
    assert diligence_list.status_code == 200
    assert len(diligence_list.json()) == 1
    assert (
        client.get(
            f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence",
            headers=funder_headers,
        ).status_code
        == 403
    )

    invalid_date_agreement = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/agreements",
        headers=headers,
        json={
            "agreement_type": "grant_agreement",
            "reference": "RCF-INVALID-DATES",
            "title": "Invalid agreement date order",
            "start_date": "2027-12-01",
            "end_date": "2027-01-01",
        },
    )
    assert invalid_date_agreement.status_code == 422

    agreement = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/agreements",
        headers=headers,
        json={
            "agreement_type": "grant_agreement",
            "reference": "RCF-2026-001",
            "title": "Regional Climate Evidence Funding Agreement",
            "scope": "Support climate evidence collection and reporting.",
            "currency": "kes",
            "value": "100000.00",
            "start_date": "2026-11-28",
            "end_date": "2027-11-30",
        },
    )
    assert agreement.status_code == 201, agreement.text
    agreement_id = agreement.json()["id"]
    invalid_transition = client.patch(
        f"/api/organizations/{organization_id}/partners/{funder_id}/agreements/{agreement_id}",
        headers=headers,
        json={"status": "active"},
    )
    assert invalid_transition.status_code == 409
    for next_status in ("review", "approved", "signed", "active"):
        if next_status == "signed":
            missing_signed_document = client.patch(
                f"/api/organizations/{organization_id}/partners/{funder_id}/agreements/{agreement_id}",
                headers=headers,
                json={"status": "signed"},
            )
            assert missing_signed_document.status_code == 409
            public_signed_document = client.patch(
                f"/api/organizations/{organization_id}/partners/{funder_id}/agreements/{agreement_id}",
                headers=headers,
                json={
                    "status": "signed",
                    "document_reference": "https://example.org/signed-agreement.pdf",
                },
            )
            assert public_signed_document.status_code == 422
        transition = client.patch(
            f"/api/organizations/{organization_id}/partners/{funder_id}/agreements/{agreement_id}",
            headers=headers,
            json={
                "status": next_status,
                **(
                    {
                        "document_reference": (
                            "private/partners/regional-climate-fund/agreements/rcf-2026-001.pdf"
                        )
                    }
                    if next_status == "signed"
                    else {}
                ),
            },
        )
        assert transition.status_code == 200, transition.text
        assert transition.json()["status"] == next_status
    immutable_agreement = client.patch(
        f"/api/organizations/{organization_id}/partners/{funder_id}/agreements/{agreement_id}",
        headers=headers,
        json={"scope": "Attempted rewrite after signature"},
    )
    assert immutable_agreement.status_code == 409
    portal_agreements = client.get(
        f"/api/organizations/{organization_id}/partner-portal/agreements",
        headers=funder_headers,
    )
    assert portal_agreements.status_code == 200, portal_agreements.text
    assert portal_agreements.json()[0]["agreements"][0]["reference"] == "RCF-2026-001"
    assert "document_reference" not in portal_agreements.json()[0]["agreements"][0]
    partner_agreements = client.get(
        f"/api/organizations/{organization_id}/partner-portal/agreements",
        headers={"Authorization": f"Bearer {accepted.json()['access_token']}"},
    )
    assert partner_agreements.status_code == 200
    assert partner_agreements.json()[0]["agreements"] == []
    failed_screening = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence",
        headers=headers,
        json={
            "review_type": "sanctions_screening",
            "status": "failed",
            "findings": "A screening exception requires remediation before portal access resumes.",
        },
    )
    assert failed_screening.status_code == 201
    assert client.get(f"{funding_base}/partner-report", headers=funder_headers).status_code == 403
    assert (
        client.get(f"{funding_base}/partner-report.csv", headers=funder_headers).status_code == 403
    )
    assert (
        client.get(
            f"/api/organizations/{organization_id}/partner-portal/agreements",
            headers=funder_headers,
        ).status_code
        == 403
    )

    reopened_screening = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence",
        headers=headers,
        json={
            "review_type": "sanctions_screening",
            "status": "pending",
            "findings": "A new sanctions re-review is underway.",
        },
    )
    assert reopened_screening.status_code == 201
    assert client.get(f"{funding_base}/partner-report", headers=funder_headers).status_code == 403

    cleared_screening = client.post(
        f"/api/organizations/{organization_id}/partners/{funder_id}/due-diligence",
        headers=headers,
        json={
            "review_type": "sanctions_screening",
            "status": "passed",
            "findings": "The screening exception was resolved and independently rechecked.",
            "next_review_at": "2027-11-28T00:00:00Z",
        },
    )
    assert cleared_screening.status_code == 201
    assert client.get(f"{funding_base}/partner-report", headers=funder_headers).status_code == 200

    mismatch = client.post(
        f"/api/organizations/{organization_id}/onboarding-invitations",
        headers=headers,
        json={
            "email": "wrong-role@example.test",
            "roles": ["funder"],
            "partner_id": partner_id,
        },
    )
    assert mismatch.status_code == 422
