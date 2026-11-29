# NextGen for Earth — Platform Tutorial Guide

**Audience:** organisation owners, administrators, programme managers, researchers, facilitators, learners and demonstration operators
**Environment:** use the dedicated staging environment for demonstrations; do not use production records as demo fixtures.
**Purpose:** provide a repeatable, role-aware walkthrough from first sign-in to programme delivery, learning, research governance and climate intelligence.

## 1. Start here

NextGen for Earth is an organisational operating platform, not only a public website. The public portal presents approved content; authenticated workspaces support operational activity; APIs enforce organisation membership and role permissions.

### Main entry points

| Experience | Route | Who should use it |
|---|---|---|
| Public website | `/` | Visitors, partners and the public |
| Learner catalogue | `/learners` | Prospective and current learners |
| Learner sign-in | `/learners/sign-in` | Learners with an account |
| Learner dashboard | `/learners` after sign-in | Learners and owner accounts with learner access |
| Staff workspace | `/workspace` | Active organisation members |
| Learning administration | `/workspace/learning-admin` | Administrators and programme managers |
| Learner support | `/workspace/learning-admin/interventions` | Authorised facilitators and programme managers |
| Research workspace | `/workspace/research` | Authorised research staff |
| Climate Studio | `/workspace/research/climate` | Climate data operators and reviewers |
| Organisation administration | `/workspace/administration` | Authorised administrators |

The staging host is `https://nextgen-web-upag.onrender.com`. API health is available at `https://nextgen-api-au53.onrender.com/api/health`.

## 2. Sign-in and role model

1. Open the correct portal for your role. Learners should use the dedicated learner sign-in page rather than a staff-only route.
2. Sign in using the account provisioned for the staging demonstration.
3. Open the workspace and confirm the organisation context shown by the application.
4. If a page returns `403`, the account is authenticated but does not have the required organisation role. Request an authorised role assignment; do not try to bypass the control with a different URL.
5. If the session has expired, sign in again. Do not share passwords, access tokens, invitation tokens or private links in presentation materials.

Roles are additive and organisation-scoped. A person may hold more than one role. The backend is the authorization boundary; hiding a menu item in the browser is not a security control.

**Identity readiness note:** Google OAuth has been configured at the service level, but interactive Google sign-in still requires an end-to-end acceptance test against the registered callback URI. SMTP delivery is intentionally not configured. Do not promise automatic email delivery of invitations or password setup links until a delivery provider is enabled and accepted.

## 3. Public visitor tutorial

1. Open the homepage and read the organisation mission and programme pillars.
2. Open programme pages to understand the public programme catalogue and published activities.
3. Open Research & Publications. Treat external or website-listed publications as source catalogue records, not automatically as organisation-authored studies.
4. Open Climate Intelligence. Inspect the source, methodology, represented period, data classification and limitations before interpreting a chart.
5. Open the learner catalogue and inspect the published course outlines before applying.
6. Use the public opportunities and contact routes to understand the visitor journey.

Public pages show approved/public projections. Draft CMS content, private membership records, learner submissions and internal review notes must remain in authenticated workspaces.

## 4. Learner tutorial

### Discover and apply

1. Open `/learners` and select a published pathway.
2. Review the course description, modules, lessons and stated learning expectations.
3. Select the application action and complete the requested application details.
4. Record the confirmation shown by the portal. An application is not an approved enrolment.
5. Wait for an authorised programme administrator to review the application. Do not promise immediate access where approval is required.

### Enter the classroom

1. Sign in at `/learners/sign-in` using the learner account.
2. Open the learner dashboard and select the approved course.
3. Work through modules in their displayed order. Open each lesson and review its text, media or linked learning resource.
4. Use the lesson completion action only after completing the activity. Confirm the saved status and progress indicator.
5. Open the assessment area. Read the instructions and due date before beginning.
6. For configured quizzes, answer every question and submit once ready. Results are scored by the server; correct-answer keys are not exposed before submission.
7. For written assignments, submit the requested response and monitor its evaluation status.
8. Check the progress and certificate area. A certificate is issued only when the configured completion conditions are met.

### Learner support and privacy

- Learners can see their own progress, attendance and mentorship context only where authorised.
- Staff intervention notes are not learner-facing.
- Do not put health, disability, safeguarding case details or other sensitive personal information into general course submissions or operational notes.
- A platform completion certificate is not professional accreditation.

## 5. Staff tutorial — author and publish learning

1. Sign in with an account that has an administrator or programme-management role.
2. Open `/workspace/learning-admin`.
3. Select an existing draft course or create a new draft course and associate it with the appropriate programme.
4. Add modules in the intended teaching sequence.
5. Add lessons under each module. Use clear titles, concise objectives, accessible content and credible source links. Add estimated durations where useful.
6. Add formative quizzes or staff-reviewed assessments where the assessment workflow is available.
7. Add learning resources. Keep private storage references private; expose only authorised resource links.
8. Preview the ordered curriculum and review every lesson, source, assessment instruction and accessibility detail.
9. Publish only after the authorised content and safeguarding review is complete. Publication creates an immutable learner-facing curriculum snapshot.
10. For a published course, use **Curriculum governance → Start a new curriculum revision**. Edit the draft course details, add/update modules and lessons, and add assessments/resources while the revision is in draft.
11. Submit the revision for review. A reviewer records a decision comment and either approves it or requests changes. A requested-changes revision returns to draft for further editing.
12. Publish only an approved revision. The revision history shows its number, status, publication time and content counts. A new enrolment receives the latest published revision; existing enrolments remain pinned to their original version.
13. Cohort risk review uses the assessments and deadlines belonging to each learner's pinned revision. Do not treat an assessment introduced in a later revision as overdue for an earlier cohort.

### Review and enrolment operations

1. Select a published course and open its enrolment queue.
2. Review each application against the published eligibility criteria and applicable safeguarding/consent controls.
3. Approve or reject with a recorded decision. Use bulk decisions only for bounded, reviewed batches.
4. Assign approved learners to an appropriate cohort when the cohort is configured and open for assignment.
5. Track learner progress, submissions, attendance and mentorship records through the course reporting panels.
6. Evaluate staff-reviewed submissions with specific, constructive feedback.
7. Use the learner support workspace to review advisory risk signals and create an owned follow-up only where the evidence supports it. Risk indicators do not automatically change a learner's enrolment or outcome.

### Cohort readiness

Demo cohorts may be seeded in draft for staff training. Do not open a real cohort until programme ownership, facilitator readiness, safeguarding, consent, accessibility, retention and learner communications have been reviewed. Synthetic demo learners are not real participants.

## 6. Researcher tutorial

1. Open `/workspace/research` with an authorised research role.
2. Inspect the published research catalogue and confirm each source URL/DOI before relying on a record.
3. Create a study concept with a clear question, scope, investigators and intended outputs.
4. Develop the proposal and protocol through the available versioned review workflow.
5. Record ethics, safeguarding and community approvals where applicable before field activity or sensitive data collection.
6. Register datasets with source, licence, provenance, access classification and responsible owner.
7. Submit datasets/files for the required review and malware scanning gates. Restricted files must remain behind authorised download grants.
8. Run analysis only against approved/available data and preserve analysis configuration and provenance.
9. Publish only outputs that have passed the required review and approval gates.

A publication imported from a public website or scholarly catalogue is a reference record; it is not proof that the organisation conducted or authored the underlying study.

## 7. Climate operator and reviewer tutorial

1. Open Climate Studio at `/workspace/research/climate` with the appropriate role.
2. Select a provider and a bounded geographic/time request. Confirm variable, units, source terms and licence before submission.
3. Submit the provider request and inspect its actual status. A request failure is not a successful ingestion.
4. Inspect the returned sample, spatial coverage, timestamps, missing values and source provenance.
5. Submit observations through the independent quality-review process.
6. Resolve or document quality flags. Ingestion does not equal scientific validation.
7. Request publication only after provider provenance, licence/attribution, scientific review and release metadata have been accepted.
8. Verify the public release page and API contain only approved, published records.

The staging climate showcase includes explicitly synthetic rainfall and temperature fixtures for product demonstration. They are not observations, forecasts, provider retrievals or scientific findings. The durable queue worker is not provisioned and queue mode remains disabled; use the bounded synchronous workflow only where provider credentials and request limits permit.

## 8. Organisation administration tutorial

1. Open `/workspace/administration` with an authorised administration role.
2. Review people and membership roles. Distinguish public directory profiles from private account and membership records.
3. Invite or assign staff only through the approved membership workflow. Verify role and organisation scope before sharing onboarding instructions.
4. Review partner records and capture evidence before marking a partner verified.
5. Review programme activities, deliverables, indicators and assignments.
6. Use CMS review and publication controls. Authors and reviewers must follow the configured separation-of-duties policy.
7. Inspect audit history for privileged actions and governance decisions.
8. Treat dashboard totals as operational records unless the underlying outcome evidence has been independently verified.

## 9. Tutorial facilitator checklist

- [ ] Confirm the build and environment before the session.
- [ ] Use a dedicated staging account and synthetic fixtures only.
- [ ] Verify the account's roles and organisation membership.
- [ ] Check the target pages and API health.
- [ ] Prepare one learner journey, one staff learning journey and one research/climate example.
- [ ] Confirm source links and data classifications before displaying evidence.
- [ ] Label synthetic, imported, provisional and unverified records accurately.
- [ ] Do not display private user identifiers, email addresses, invitation links, API keys or tokens.
- [ ] Allow learners to ask questions and complete the task themselves; avoid sharing operator credentials.
- [ ] Record issues and feedback without recording sensitive personal information.

## 10. Troubleshooting

| Symptom | First check | Safe response |
|---|---|---|
| Sign-in page redirects unexpectedly | Correct portal and session state | Sign out and use the dedicated portal sign-in route |
| `403 Forbidden` | Organisation membership and role | Ask an administrator to grant the appropriate role |
| Course not visible | Course publication and learner eligibility | Confirm it is published and the learner is approved |
| Lesson completion appears stale | Save confirmation vs dashboard refresh | Reload the classroom; do not repeat the completion action blindly |
| Quiz unavailable | Approved enrolment, due date and quiz configuration | Check with course staff; do not expose answer keys |
| Climate request fails | Provider credentials, bounds, date range, quota and service logs | Report the provider error; do not substitute synthetic values as live data |
| Public content missing | CMS approval/publication state | Keep draft content private until approved |

## 11. Related operator documentation

- [Learning management operations](operations/learning-management.md)
- [Identity and onboarding](IDENTITY_AND_ONBOARDING.md)
- [Research and climate intelligence blueprint](RESEARCH_AND_CLIMATE_INTELLIGENCE_BLUEPRINT.md)
- [Public climate intelligence](PUBLIC_CLIMATE_INTELLIGENCE.md)
- [Founder demonstration and handover](FOUNDER_DEMONSTRATION.md)
- [Seven-minute demo runbook](pitch/DEMO_RUNBOOK_7_MIN.md)
- [Presentation workflow](pitch/PRESENTATION_WORKFLOW.md)

---

**Training disclaimer:** the staging curriculum is pilot material and requires subject-matter, clinical (where relevant), safeguarding, accessibility and community review. It is not accredited training and must not be used as a substitute for approved professional instruction.
