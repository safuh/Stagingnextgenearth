"""Tests for programme activity scheduling and participant assignment."""

import asyncio
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine

from stagingnextgenearth.app import create_app
from stagingnextgenearth.core.config import Environment, Settings
from stagingnextgenearth.core.database import Base


def _auth(client: TestClient, identifier: str) -> dict[str, str]:
    password = "correct horse battery staple"
    assert (
        client.post(
            "/api/auth/register",
            json={"identifier": identifier, "password": password},
        ).status_code
        == 201
    )
    login = client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_programme_activity_and_participant_allocation(tmp_path: Path) -> None:
    url = f"sqlite+aiosqlite:///{tmp_path / 'programme-operations.db'}"
    engine = create_async_engine(url)

    async def prepare() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        await engine.dispose()

    asyncio.run(prepare())
    settings = Settings(
        environment=Environment.TEST,
        database_url=url,
        jwt_secret_key="test-only-signing-secret-that-is-long-enough",
    )
    with TestClient(create_app(settings)) as client:
        manager = _auth(client, "ops-manager@example.org")
        participant = _auth(client, "ops-participant@example.org")
        partner = _auth(client, "ops-partner@example.org")
        org = client.post(
            "/api/organizations",
            headers=manager,
            json={"name": "Operations Test", "slug": "operations-test"},
        )
        assert org.status_code == 201
        org_id = org.json()["id"]
        partner_record = client.post(
            f"/api/organizations/{org_id}/partners",
            headers=manager,
            json={"name": "Operations Research Partner", "partner_type": "ngo"},
        )
        assert partner_record.status_code == 201, partner_record.text
        partner_id = partner_record.json()["id"]
        partner_verified = client.patch(
            f"/api/organizations/{org_id}/partners/{partner_id}",
            headers=manager,
            json={"verification_state": "verified", "relationship_status": "active"},
        )
        assert partner_verified.status_code == 200
        invitation = client.post(
            f"/api/organizations/{org_id}/memberships",
            headers=manager,
            json={"identifier": "ops-partner@example.org", "role": "institutional_partner"},
        )
        assert invitation.status_code == 201
        accepted_partner = client.post(
            f"/api/organizations/{org_id}/memberships/{invitation.json()['id']}/accept",
            headers=partner,
        )
        assert accepted_partner.status_code == 200
        access_grant = client.post(
            f"/api/organizations/{org_id}/partners/{partner_id}/memberships",
            headers=manager,
            json={"membership_id": invitation.json()["id"]},
        )
        assert access_grant.status_code == 201, access_grant.text
        programmes = f"/api/organizations/{org_id}/programmes"
        programme = client.post(
            programmes,
            headers=manager,
            json={"title": "Tree growing programme", "slug": "tree-growing"},
        )
        assert programme.status_code == 201
        partner_link = client.post(
            f"/api/organizations/{org_id}/partners/{partner_id}/programmes",
            headers=manager,
            json={
                "programme_id": programme.json()["id"],
                "partner_role": "research_partner",
                "status": "active",
            },
        )
        assert partner_link.status_code == 201, partner_link.text
        base = f"{programmes}/{programme.json()['id']}"
        planned = client.post(f"{base}/status", headers=manager, json={"status": "planned"})
        assert planned.status_code == 200
        activated = client.post(f"{base}/status", headers=manager, json={"status": "active"})
        assert activated.status_code == 200
        public_programmes = client.get("/api/public/organizations/operations-test/programmes")
        assert public_programmes.status_code == 200
        assert [row["id"] for row in public_programmes.json()] == [programme.json()["id"]]

        updated_programme = client.patch(
            f"{programmes}/{programme.json()['id']}",
            headers=manager,
            json={
                "title": "Community tree restoration",
                "summary": "Community-led restoration and monitoring.",
                "start_date": "2026-12-01",
                "end_date": "2027-12-01",
            },
        )
        assert updated_programme.status_code == 200
        assert updated_programme.json()["title"] == "Community tree restoration"
        assert (
            client.patch(
                f"{programmes}/{programme.json()['id']}",
                headers=manager,
                json={"slug": "tree-growing"},
            ).status_code
            == 200
        )
        project = client.post(
            f"/api/organizations/{org_id}/projects",
            headers=manager,
            json={
                "title": "Community tree nurseries",
                "summary": "Establish locally managed tree nurseries.",
                "programme_id": programme.json()["id"],
                "county": "Kisii",
            },
        )
        assert project.status_code == 201
        linked_projects = client.get(
            f"{programmes}/{programme.json()['id']}/projects",
            headers=manager,
        )
        assert linked_projects.status_code == 200
        assert [row["id"] for row in linked_projects.json()] == [project.json()["id"]]
        public_projects = client.get(
            "/api/public/organizations/operations-test/programmes/tree-growing/projects"
        )
        assert public_projects.status_code == 200
        assert [row["id"] for row in public_projects.json()] == [project.json()["id"]]
        assert "organization_id" not in public_projects.json()[0]
        assert (
            client.get(
                "/api/public/organizations/operations-test/programmes/missing-programme/projects"
            ).status_code
            == 404
        )
        assert (
            client.get(
                f"{programmes}/missing-programme/projects",
                headers=manager,
            ).status_code
            == 404
        )

        # Existing active youth volunteers can apply to additional programmes.
        member_volunteer = _auth(client, "ops-member-volunteer@example.org")
        member_invitation = client.post(
            f"/api/organizations/{org_id}/memberships",
            headers=manager,
            json={"identifier": "ops-member-volunteer@example.org", "role": "youth_volunteer"},
        )
        assert member_invitation.status_code == 201
        member_acceptance = client.post(
            f"/api/organizations/{org_id}/memberships/{member_invitation.json()['id']}/accept",
            headers=member_volunteer,
        )
        assert member_acceptance.status_code == 200
        member_application = client.post(
            f"{base}/volunteer-applications",
            headers=member_volunteer,
            json={
                "participation_type": "ambassador",
                "interest": "I can support local outreach and environmental learning activities.",
                "availability": "School holidays",
            },
        )
        assert member_application.status_code == 201
        member_approval = client.post(
            f"{base}/volunteer-applications/{member_application.json()['id']}/decision",
            headers=manager,
            json={"decision": "approved", "safeguarding_verified": True},
        )
        assert member_approval.status_code == 200
        assert member_approval.json()["status"] == "approved"
        assert (
            client.get(
                f"/api/organizations/{org_id}/memberships/me", headers=member_volunteer
            ).json()["role"]
            == "youth_volunteer"
        )

        application = client.post(
            f"{base}/volunteer-applications",
            headers=participant,
            json={
                "participation_type": "volunteer",
                "interest": "I want to support community tree growing and monitoring.",
                "availability": "Weekends",
            },
        )
        assert application.status_code == 201
        application_id = application.json()["id"]
        assert application.json()["status"] == "pending"
        manager_queue = client.get(f"{base}/volunteer-applications", headers=manager)
        assert manager_queue.status_code == 200
        applicant = next(row for row in manager_queue.json() if row["id"] == application_id)
        assert applicant["applicant_identifier"] == "ops-participant@example.org"
        personal_applications = client.get(
            f"/api/organizations/{org_id}/my-volunteer-applications",
            headers=participant,
        )
        assert personal_applications.status_code == 200
        assert [item["id"] for item in personal_applications.json()] == [application_id]
        assert (
            client.get(
                f"/api/organizations/{org_id}/my-volunteer-applications",
                headers=manager,
            ).json()
            == []
        )
        assert (
            client.post(
                f"{base}/volunteer-applications",
                headers=participant,
                json={
                    "participation_type": "volunteer",
                    "interest": "I want to support community tree growing and monitoring.",
                },
            ).status_code
            == 409
        )

        approved_without_safeguarding = client.post(
            f"{base}/volunteer-applications/{application_id}/decision",
            headers=manager,
            json={"decision": "approved"},
        )
        assert approved_without_safeguarding.status_code == 409
        approved = client.post(
            f"{base}/volunteer-applications/{application_id}/decision",
            headers=manager,
            json={"decision": "approved", "safeguarding_verified": True},
        )
        assert approved.status_code == 200
        activity = client.post(
            f"{base}/activities",
            headers=manager,
            json={
                "title": "Community planting day",
                "location": "Kisii",
                "start_at": "2026-12-01T08:00:00+03:00",
                "end_at": "2026-12-01T12:00:00+03:00",
            },
        )
        assert activity.status_code == 201
        activity_id = activity.json()["id"]
        started = client.post(
            f"{base}/activities/{activity_id}/status",
            headers=manager,
            json={"status": "in_progress"},
        )
        assert started.status_code == 200
        completed = client.post(
            f"{base}/activities/{activity_id}/status",
            headers=manager,
            json={"status": "completed"},
        )
        assert completed.status_code == 200
        invalid_transition = client.post(
            f"{base}/activities/{activity_id}/status",
            headers=manager,
            json={"status": "in_progress"},
        )
        assert invalid_transition.status_code == 409
        assert client.get(f"{base}/activities", headers=participant).status_code == 200
        assignment = client.post(
            f"{base}/activities/{activity_id}/volunteers",
            headers=manager,
            json={"user_id": application.json()["user_id"]},
        )
        assert assignment.status_code == 201
        assert assignment.json()["status"] == "assigned"
        personal_allocations = client.get(
            f"/api/organizations/{org_id}/my-volunteer-allocations",
            headers=participant,
        )
        assert personal_allocations.status_code == 200
        assert personal_allocations.json()[0]["activity_title"] == "Community planting day"
        assert (
            client.get(
                f"/api/organizations/{org_id}/my-volunteer-allocations",
                headers=manager,
            ).json()
            == []
        )
        allocation_status_url = (
            f"{base}/activities/{activity_id}/volunteers/{assignment.json()['id']}/status"
        )
        assert (
            client.post(
                allocation_status_url,
                headers=participant,
                json={"status": "completed"},
            ).status_code
            == 403
        )
        allocation_completed = client.post(
            allocation_status_url,
            headers=manager,
            json={"status": "completed"},
        )
        assert allocation_completed.status_code == 200
        assert allocation_completed.json()["status"] == "completed"
        assert (
            client.post(
                allocation_status_url,
                headers=manager,
                json={"status": "withdrawn"},
            ).status_code
            == 409
        )
        attendance_url = f"{base}/activities/{activity_id}/attendance"
        attendance_denied = client.post(
            attendance_url,
            headers=participant,
            json={"user_id": application.json()["user_id"], "attendance_status": "present"},
        )
        assert attendance_denied.status_code == 403
        attendance = client.post(
            attendance_url,
            headers=manager,
            json={
                "user_id": application.json()["user_id"],
                "attendance_status": "present",
                "note": "Checked against activity register",
            },
        )
        assert attendance.status_code == 201
        assert attendance.json()["attendance_status"] == "present"
        attendance_duplicate = client.post(
            attendance_url,
            headers=manager,
            json={"user_id": application.json()["user_id"], "attendance_status": "late"},
        )
        assert attendance_duplicate.status_code == 409
        attendance_list = client.get(attendance_url, headers=manager)
        assert attendance_list.status_code == 200
        assert len(attendance_list.json()) == 1
        assert attendance_list.json()[0]["user_id"] == application.json()["user_id"]
        assert client.get(attendance_url, headers=participant).status_code == 403
        delivery_summary = client.get(f"{base}/delivery-summary", headers=manager)
        assert delivery_summary.status_code == 200
        assert delivery_summary.json()["activities_total"] == 1
        assert delivery_summary.json()["activities_completed"] == 1
        assert delivery_summary.json()["volunteers_completed"] == 1
        assert delivery_summary.json()["attendance_total"] == 1
        assert delivery_summary.json()["attendance_present"] == 1
        portfolio = client.get(
            f"/api/organizations/{org_id}/delivery-overview",
            headers=manager,
        )
        assert portfolio.status_code == 200
        portfolio_body = portfolio.json()
        assert portfolio_body["programmes_total"] == 1
        assert portfolio_body["programmes_active"] == 1
        assert portfolio_body["activities_completed"] == 1
        assert portfolio_body["volunteers_completed"] == 1
        assert portfolio_body["attendance_present"] == 1
        assert portfolio_body["programmes"][0]["programme_title"] == "Community tree restoration"
        assert (
            client.get(
                f"/api/organizations/{org_id}/delivery-overview",
                headers=participant,
            ).status_code
            == 403
        )
        assert (
            client.get(
                f"/api/organizations/{org_id}/delivery-overview",
                headers=partner,
            ).status_code
            == 403
        )

        delivery_export = client.get(
            f"/api/organizations/{org_id}/delivery-overview/export",
            headers=manager,
        )
        assert delivery_export.status_code == 200
        assert delivery_export.headers["content-type"].startswith("text/csv")
        assert delivery_export.content.startswith(b"\xef\xbb\xbf")
        assert "organisation_total,activities_completed,1" in delivery_export.text
        assert "Community tree restoration" in delivery_export.text
        assert (
            client.get(
                f"/api/organizations/{org_id}/delivery-overview/export",
                headers=participant,
            ).status_code
            == 403
        )

        duplicate = client.post(
            f"{base}/activities/{activity_id}/volunteers",
            headers=manager,
            json={"user_id": application.json()["user_id"]},
        )
        assert duplicate.status_code == 409

        indicator = client.post(
            f"{base}/indicators",
            headers=manager,
            json={
                "key": "trees_established",
                "title": "Trees established",
                "unit": "trees",
                "direction": "increase",
                "baseline_value": 0,
                "target_value": 1000,
            },
        )
        assert indicator.status_code == 201
        indicator_id = indicator.json()["id"]
        duplicate_indicator = client.post(
            f"{base}/indicators",
            headers=manager,
            json={
                "key": "trees_established",
                "title": "Duplicate trees indicator",
                "unit": "trees",
            },
        )
        assert duplicate_indicator.status_code == 409
        measurement = client.post(
            f"{base}/indicators/{indicator_id}/measurements",
            headers=manager,
            json={
                "period_start": "2026-11-01",
                "period_end": "2026-11-30",
                "value": 250,
                "notes": "Verified planting register total",
            },
        )
        assert measurement.status_code == 201
        progress = client.get(f"{base}/indicators", headers=participant)
        assert progress.status_code == 200
        assert progress.json()[0]["latest_measurement"]["value"] == 250
        assert progress.json()[0]["progress_percent"] == 25
        history = client.get(
            f"{base}/indicators/{indicator_id}/measurements",
            headers=participant,
        )
        assert history.status_code == 200
        assert len(history.json()) == 1

        participation = client.post(
            f"{base}/participation",
            headers=manager,
            json={
                "participant_group": "school",
                "group_name": "Local school environmental club",
                "participant_count": 32,
                "period_start": "2026-11-01",
                "period_end": "2026-11-30",
                "notes": "Aggregate attendance from the club register",
            },
        )
        assert participation.status_code == 201
        assert participation.json()["participant_count"] == 32
        participation_list = client.get(f"{base}/participation", headers=participant)
        assert participation_list.status_code == 200
        assert participation_list.json()[0]["participant_group"] == "school"
        small_cohort = client.post(
            f"{base}/participation",
            headers=manager,
            json={
                "participant_group": "youth_group",
                "group_name": "Small pilot group",
                "participant_count": 4,
                "period_start": "2026-11-01",
                "period_end": "2026-11-30",
            },
        )
        assert small_cohort.status_code == 201
        partner_report = client.get(f"{base}/partner-reporting", headers=partner)
        assert partner_report.status_code == 200
        report_body = partner_report.json()
        assert report_body["programme_title"] == "Community tree restoration"
        assert report_body["indicators"][0]["latest_value"] == 250
        assert report_body["participation"] == [
            {
                "participant_group": "school",
                "participant_count": 32,
                "period_start": "2026-11-01",
                "period_end": "2026-11-30",
            }
        ]
        assert "recorded_by" not in report_body["participation"][0]
        partner_csv = client.get(f"{base}/partner-reporting.csv", headers=partner)
        assert partner_csv.status_code == 200
        assert "text/csv" in partner_csv.headers["content-type"]
        assert "Community tree restoration" in partner_csv.text
        assert "Small pilot group" not in partner_csv.text
        assert "recorded_by" not in partner_csv.text
        assert "private, no-store" in partner_csv.headers["cache-control"]
        assert client.get(f"{base}/partner-reporting.csv", headers=participant).status_code == 403
        newer_measurement = client.post(
            f"{base}/indicators/{indicator_id}/measurements",
            headers=manager,
            json={
                "period_start": "2026-12-01",
                "period_end": "2026-12-31",
                "value": 500,
                "notes": "Subsequent reporting period",
            },
        )
        assert newer_measurement.status_code == 201
        refreshed_partner_report = client.get(f"{base}/partner-reporting", headers=partner)
        assert refreshed_partner_report.status_code == 200
        assert refreshed_partner_report.json()["indicators"][0]["latest_value"] == 500
        assert refreshed_partner_report.json()["indicators"][0]["progress_percent"] == 50
        assert client.get(f"{base}/partner-reporting", headers=participant).status_code == 403
        assert (
            client.get(
                f"/api/organizations/{org_id}/programmes/not-a-programme/partner-reporting",
                headers=partner,
            ).status_code
            == 404
        )

        goal = client.post(
            f"{base}/goals",
            headers=manager,
            json={"title": "Restore native woodland", "target_date": "2027-12-31"},
        )
        assert goal.status_code == 201
        goal_id = goal.json()["id"]
        assert (
            client.post(
                f"{base}/goals/{goal_id}/status",
                headers=manager,
                json={"status": "active"},
            ).json()["status"]
            == "active"
        )
        milestone = client.post(
            f"{base}/goals/{goal_id}/milestones",
            headers=manager,
            json={"title": "Complete baseline survey", "due_date": "2027-02-01"},
        )
        assert milestone.status_code == 201
        milestone_id = milestone.json()["id"]
        assert (
            client.post(
                f"{base}/milestones/{milestone_id}/status",
                headers=manager,
                json={"status": "in_progress"},
            ).json()["status"]
            == "in_progress"
        )
        task = client.post(
            f"{base}/assignments",
            headers=manager,
            json={
                "title": "Collect site observations",
                "assigned_to": application.json()["user_id"],
                "milestone_id": milestone_id,
                "priority": "high",
                "due_date": "2027-01-20",
            },
        )
        assert task.status_code == 201
        task_id = task.json()["id"]
        assert client.get(f"{base}/assignments", headers=participant).json()[0]["id"] == task_id
        assert (
            client.post(
                f"{base}/assignments/{task_id}/status",
                headers=participant,
                json={"status": "in_progress"},
            ).json()["status"]
            == "in_progress"
        )
        assert (
            client.post(
                f"{base}/assignments/{task_id}/status",
                headers=participant,
                json={"status": "completed"},
            ).json()["completed_at"]
            is not None
        )
        assert (
            client.post(
                f"{base}/assignments/{task_id}/status",
                headers=participant,
                json={"status": "in_progress"},
            ).status_code
            == 409
        )
        assignment_activity = client.get(
            f"{base}/planning-activity",
            headers=manager,
        )
        assert assignment_activity.status_code == 200
        assignment_events = [
            event
            for event in assignment_activity.json()
            if event["entity_type"] == "assignment" and event["entity_id"] == task_id
        ]
        assert [event["action"] for event in assignment_events] == [
            "status_changed",
            "status_changed",
            "assigned",
        ]
        assert assignment_events[0]["details"] == {
            "from": "in_progress",
            "to": "completed",
        }
        assert assignment_events[-1]["details"]["assigned_to"] == application.json()["user_id"]
        assert (
            client.get(
                f"{base}/planning-activity",
                headers=participant,
            ).status_code
            == 403
        )
        assert client.get(f"{base}/goals", headers=participant).status_code == 200
        assert client.get(f"{base}/milestones", headers=participant).status_code == 200
        completed_milestone = client.post(
            f"{base}/milestones/{milestone_id}/status",
            headers=manager,
            json={"status": "completed"},
        )
        assert completed_milestone.status_code == 200

        programme_id = programme.json()["id"]
        deliverable_url = f"/api/organizations/{org_id}/programmes/{programme_id}/deliverables"
        deliverable = client.post(
            deliverable_url,
            headers=manager,
            json={
                "title": "Verified baseline survey",
                "description": "Baseline survey results for the restoration sites.",
                "due_date": "2027-02-15",
                "assigned_to": application.json()["user_id"],
            },
        )
        assert deliverable.status_code == 201
        assert deliverable.json()["assigned_to"] == application.json()["user_id"]
        deliverable_id = deliverable.json()["id"]
        assert client.get(deliverable_url, headers=partner).json() == []
        contributor_deliverables = client.get(deliverable_url, headers=participant)
        assert contributor_deliverables.status_code == 200
        assert [item["id"] for item in contributor_deliverables.json()] == [deliverable_id]
        denied_submission = client.post(
            f"{deliverable_url}/{deliverable_id}/submit",
            headers=partner,
            json={"evidence_url": "https://example.org/evidence/baseline"},
        )
        assert denied_submission.status_code == 403
        submitted = client.post(
            f"{deliverable_url}/{deliverable_id}/submit",
            headers=participant,
            json={"evidence_url": "https://example.org/evidence/baseline"},
        )
        assert submitted.status_code == 200
        assert submitted.json()["status"] == "submitted"
        accepted = client.post(
            f"{deliverable_url}/{deliverable_id}/decision",
            headers=manager,
            json={"decision": "accepted", "note": "Evidence reviewed."},
        )
        assert accepted.status_code == 200
        deliverable_events_url = f"{deliverable_url}/{deliverable_id}/events"
        manager_history = client.get(deliverable_events_url, headers=manager)
        assert manager_history.status_code == 200
        assert [event["action"] for event in manager_history.json()] == [
            "created",
            "assigned",
            "evidence_submitted",
            "accepted",
        ]
        contributor_history = client.get(deliverable_events_url, headers=participant)
        assert contributor_history.status_code == 200
        assert contributor_history.json()[-1]["action"] == "accepted"
        assert client.get(deliverable_events_url, headers=partner).status_code == 403

        activity_feed = client.get(f"{deliverable_url}/activity", headers=manager)
        assert activity_feed.status_code == 200
        assert activity_feed.json()[0]["deliverable_id"] == deliverable_id
        assert activity_feed.json()[0]["deliverable_title"] == "Verified baseline survey"
        assert activity_feed.json()[0]["action"] == "accepted"
        assert client.get(f"{deliverable_url}/activity", headers=participant).status_code == 403
        assert client.get(f"{deliverable_url}/activity", headers=partner).status_code == 403
        unified_timeline = client.get(
            f"/api/organizations/{org_id}/programmes/{programme_id}/activity-timeline",
            headers=manager,
        )
        assert unified_timeline.status_code == 200
        timeline = unified_timeline.json()
        timeline_types = {event["entity_type"] for event in timeline}
        assert {
            "goal",
            "milestone",
            "indicator",
            "measurement",
            "assignment",
            "activity",
            "volunteer_allocation",
            "deliverable",
        }.issubset(timeline_types)
        assert timeline == sorted(
            timeline,
            key=lambda event: (event["created_at"], event["id"]),
            reverse=True,
        )
        assert (
            client.get(
                f"/api/organizations/{org_id}/programmes/{programme_id}/activity-timeline",
                headers=participant,
            ).status_code
            == 403
        )
        assert (
            client.get(
                f"/api/organizations/{org_id}/programmes/missing-programme/activity-timeline",
                headers=manager,
            ).status_code
            == 404
        )

        public_report = client.get(
            "/api/public/organizations/operations-test/programmes/tree-growing/report"
        )
        assert public_report.status_code == 200
        report = public_report.json()
        assert report["milestones"][0]["title"] == "Complete baseline survey"
        assert report["milestones"][0]["goal_title"] == "Restore native woodland"
        assert report["deliverables"][0]["title"] == "Verified baseline survey"
        assert report["indicators"][0]["latest_value"] == 500
        assert report["indicators"][0]["progress_percent"] == 50
        assert "evidence_url" not in report["deliverables"][0]
        assert "assigned_to" not in report["deliverables"][0]
        assert "reported_by" not in report["indicators"][0]
        assert (
            client.get(
                "/api/public/organizations/operations-test/programmes/missing-programme/report"
            ).status_code
            == 404
        )


def test_partner_portal_lists_only_explicitly_linked_programmes(tmp_path: Path) -> None:
    url = f"sqlite+aiosqlite:///{tmp_path / 'partner-scope.db'}"
    engine = create_async_engine(url)

    async def prepare() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        await engine.dispose()

    asyncio.run(prepare())
    settings = Settings(
        environment=Environment.TEST,
        database_url=url,
        jwt_secret_key="test-only-signing-secret-that-is-long-enough",
    )
    with TestClient(create_app(settings)) as client:
        admin = _auth(client, "scope-admin@example.org")
        partner = _auth(client, "scope-partner@example.org")
        organization = client.post(
            "/api/organizations",
            headers=admin,
            json={"name": "Partner Scope Test", "slug": "partner-scope-test"},
        ).json()
        org_id = organization["id"]
        partner_record = client.post(
            f"/api/organizations/{org_id}/partners",
            headers=admin,
            json={"name": "Verified Research Partner", "partner_type": "ngo"},
        )
        partner_id = partner_record.json()["id"]
        assert (
            client.patch(
                f"/api/organizations/{org_id}/partners/{partner_id}",
                headers=admin,
                json={"verification_state": "verified", "relationship_status": "active"},
            ).status_code
            == 200
        )
        invitation = client.post(
            f"/api/organizations/{org_id}/memberships",
            headers=admin,
            json={"identifier": "scope-partner@example.org", "role": "institutional_partner"},
        )
        assert invitation.status_code == 201
        assert (
            client.post(
                f"/api/organizations/{org_id}/memberships/{invitation.json()['id']}/accept",
                headers=partner,
            ).status_code
            == 200
        )
        grant = client.post(
            f"/api/organizations/{org_id}/partners/{partner_id}/memberships",
            headers=admin,
            json={"membership_id": invitation.json()["id"]},
        )
        assert grant.status_code == 201, grant.text

        programmes_url = f"/api/organizations/{org_id}/programmes"
        linked = client.post(
            programmes_url,
            headers=admin,
            json={"title": "Linked Programme", "slug": "linked-programme"},
        )
        unrelated = client.post(
            programmes_url,
            headers=admin,
            json={"title": "Unrelated Programme", "slug": "unrelated-programme"},
        )
        assert linked.status_code == unrelated.status_code == 201
        assert (
            client.post(
                f"/api/organizations/{org_id}/partners/{partner_id}/programmes",
                headers=admin,
                json={
                    "programme_id": linked.json()["id"],
                    "partner_role": "research_partner",
                    "status": "active",
                },
            ).status_code
            == 201
        )

        visible = client.get(programmes_url, headers=partner)
        assert visible.status_code == 200
        assert [row["id"] for row in visible.json()] == [linked.json()["id"]]
        denied = client.get(
            f"{programmes_url}/{unrelated.json()['id']}/partner-reporting",
            headers=partner,
        )
        assert denied.status_code == 404
        revoked = client.delete(
            f"/api/organizations/{org_id}/partners/{partner_id}/memberships/{grant.json()['id']}",
            headers=admin,
        )
        assert revoked.status_code == 204
        assert client.get(programmes_url, headers=partner).json() == []
        assert (
            client.get(
                f"/api/organizations/{org_id}/programmes/{linked.json()['id']}/partner-reporting",
                headers=partner,
            ).status_code
            == 403
        )
    asyncio.run(engine.dispose())
