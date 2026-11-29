# NextGen for Earth — Presentation and Demonstration Workflow

**Purpose:** turn the live platform into a repeatable, evidence-led presentation for leadership, funders, institutional partners and programme stakeholders.
**Recommended formats:** 7-minute executive introduction, 12-minute product demonstration, or 20-minute guided walkthrough.
**Source of truth:** the current staging build and its verified workflows, not a slide deck or an old screenshot.

## 1. Presentation outcomes

At the end of the presentation, the audience should understand:

1. The organisational problem NextGen for Earth is addressing.
2. How the platform connects public engagement, organisation operations, programmes, learning, research and climate intelligence.
3. Which workflows are operational in the demonstrated environment.
4. Which records are synthetic, imported, provisional or still awaiting independent review.
5. What decisions, owners and evidence are needed for a controlled pilot.

Do not promise capabilities based only on a roadmap, mock-up, local branch or unaccepted integration.

## 2. Roles and ownership

| Role | Responsibility |
|---|---|
| Presentation owner | Audience, objective, timing, narrative and final sign-off |
| Platform operator | Staging access, account readiness, browser tabs and live navigation |
| Product narrator | Explains workflows, user value and current limitations |
| Evidence owner | Confirms source provenance, data classifications and metric definitions |
| Note taker | Captures decisions, questions, owners and follow-up dates |
| Technical backup | Handles connectivity, login, API and deployment issues |

For a small session one person may cover several roles, but the evidence and note-taking responsibilities must still be assigned.

## 3. Choose the presentation path

### Seven-minute executive path

| Time | Segment | Show |
|---|---|---|
| 0:00–0:40 | Mission and proposition | Public homepage, programme pillars |
| 0:40–1:30 | Organisation operations | Admin overview, people, partner and governance controls |
| 1:30–2:30 | Research | Public research catalogue and a governed study record |
| 2:30–3:20 | Climate intelligence | Public hub, methodology and synthetic-data disclosure |
| 3:20–4:30 | Learning | Four published pathways, classroom, progress and quizzes |
| 4:30–5:40 | Delivery operations | Programme, cohort and learner-support workflows |
| 5:40–7:00 | Decision and next steps | Pilot owners, reviewers, data validation and approval gates |

### Twelve-minute product path

| Time | Segment | Show |
|---|---|---|
| 0:00–1:00 | Public proposition | Homepage and programme catalogue |
| 1:00–2:30 | Climate | Published staging showcase, methodology, source and limitations |
| 2:30–4:00 | Research | Publication catalogue, study/protocol/dataset governance |
| 4:00–5:30 | Climate Studio | Bounded provider request and review/publication gates; show live data only if the request succeeded |
| 5:30–7:30 | Learning | Learner catalogue, classroom, quizzes and progress; then staff administration |
| 7:30–9:30 | Organisation delivery | People, partners, programmes and volunteer workflows |
| 9:30–11:00 | Governance | CMS review, audit history and reporting definitions |
| 11:00–12:00 | Close | Confirm pilot decisions and accountable owners |

### Twenty-minute guided path

Use the [founder demonstration and handover](../FOUNDER_DEMONSTRATION.md). Add time for a learner completing a lesson/quiz, a staff member reviewing an application, and a researcher inspecting source provenance. Do not add live provider calls unless they have been pre-tested and are bounded.

## 4. Preparation workflow (T-1 day to T-15 minutes)

### T-1 day: scope and evidence

- [ ] Confirm audience, presentation length, desired decision and technical depth.
- [ ] Assign presentation owner, operator, evidence owner and note taker.
- [ ] Review the current milestone and deployment state; identify features still in progress.
- [ ] Confirm the current staging commit and capture deployment evidence.
- [ ] Review every metric, public claim, publication source and climate dataset that will be shown.
- [ ] Mark each item as verified operational record, website-reported claim, imported source record, synthetic fixture, provisional content or roadmap item.
- [ ] Choose one main story and remove screens that do not support the objective.
- [ ] Prepare a short slide narrative: problem, operating model, product proof, governance, pilot ask.

### T-2 hours: environment rehearsal

- [ ] Open the public site and API health endpoint.
- [ ] Sign in using dedicated staging accounts; verify roles and tenant context.
- [ ] Test each route in the run of show, including the learner portal and staff learning workspace.
- [ ] Verify that the target course is published and its classroom is accessible to the demonstration learner.
- [ ] Verify the staff account can review the intended learner/application record.
- [ ] Confirm research publication links and source metadata.
- [ ] Confirm climate source labels, data classification, period and methodology. Read the synthetic-data disclaimer before showing the staging climate series.
- [ ] Confirm no secrets, personal email addresses, private learner identifiers or invitation tokens are visible.
- [ ] Capture a few screenshots as a fallback, labelled with their capture date and staging build. Do not present stale screenshots as live screens.

### T-15 minutes: final readiness

- [ ] Close unrelated browser tabs and disable notifications.
- [ ] Set browser zoom and window size for readability.
- [ ] Keep the runbook, backup screenshots and technical contact details available separately.
- [ ] Confirm the operator account is still authenticated.
- [ ] Confirm the note taker has the decision/action log template.
- [ ] Agree on a timekeeper signal and the fallback route if a live screen fails.

## 5. Live presentation sequence

1. **Frame the problem.** Explain the fragmentation between public information, programme delivery, learning, research evidence and climate data.
2. **Show the public experience.** Demonstrate how visitors discover programmes, research, climate information and learning opportunities.
3. **Show the operating layer.** Explain organisation membership, role-based workspaces, partner and programme operations, approvals and auditability.
4. **Demonstrate one learner journey.** Discover a course, sign in, open a lesson, complete it, attempt a quiz and inspect progress. Use only a dedicated staging learner.
5. **Demonstrate one staff journey.** Review an application, manage a cohort or inspect a learner progress record. Clearly distinguish seeded fixtures from real participants.
6. **Demonstrate evidence governance.** Open a research source and climate release; show provenance, review and publication boundaries.
7. **Close with the pilot ask.** Name the decisions and accountable owners needed to validate and operate the next phase.

Narrate the user objective and result, not every button. Avoid making the audience wait while searching through menus or running untested integrations.

## 6. Evidence and claims control

Use these descriptions consistently:

| Record or capability | Approved presentation language | Do not say |
|---|---|---|
| Synthetic staging climate series | Deterministic synthetic product fixtures | Live weather, measured conditions, forecast or scientific finding |
| Website-reported impact figure | Figure reported on the organisation website | Audited or independently verified impact |
| Imported publication listing | Public-source publication catalogue entry | Organisation-authored study unless verified |
| Partner prospect | Candidate partner record | Signed or verified partnership |
| Synthetic learner journey | Non-loginable staging demonstration record | Real participant or programme outcome |
| Pilot curriculum | Substantive pilot content pending review | Accredited or finally approved training |
| Provider adapter | Integration workflow available for bounded testing | Live provider data unless the actual request succeeded |
| Google OAuth configuration | Configured callback/start flow pending interactive acceptance | Fully accepted production sign-in |
| SMTP | Not configured | Email invitation or verification delivery is live |
| Climate queue | Durable queue code present; worker not provisioned and mode disabled | Background jobs are executing |
| Roadmap item | Planned or in progress | Available in the live platform |

## 7. Failure and fallback protocol

- **Public page unavailable:** use the API health result to determine whether the issue is web-only or service-wide. Switch to a dated screenshot only after explaining that it is a fallback capture.
- **Authentication failure:** do not improvise with a personal account. Switch to the pre-approved read-only public walkthrough and record the issue.
- **Learner workflow failure:** do not create or alter live enrolments in front of the audience. Use the prepared synthetic learner view only if its status and purpose are clearly disclosed.
- **Provider request failure:** show the recorded failure state and explain that live provider retrieval is not available in this session. Never replace it with a synthetic result without an explicit label.
- **Unexpected private data:** stop sharing the screen, close the record and report the exposure through the internal security process.
- **Time overrun:** skip optional detail and move to the pilot decision. Do not skip a necessary synthetic-data or evidence limitation disclosure.

## 8. Audience interaction and Q&A

Use the following sequence for questions:

1. Clarify whether the question concerns current functionality, configuration, governance or roadmap.
2. Demonstrate the relevant current workflow only if it was tested.
3. State what is not yet verified.
4. Capture the question, decision required, owner and due date.
5. Do not commit to a delivery date or integration on behalf of the technical/product owner.

Suggested questions to ask the audience:

- Which programme or learning pathway should be the first controlled pilot?
- Who owns curriculum subject-matter and safeguarding review?
- Which partner and research records have authoritative evidence owners?
- Which climate datasets and publication standards are acceptable to the organisation?
- Which roles should approve, publish and audit each class of record?
- What operational outcome would justify expanding beyond the pilot?

## 9. Follow-up workflow (within one business day)

- [ ] Send the presentation materials and links that are approved for sharing.
- [ ] Share a concise decision log: decision, owner, due date, dependencies and status.
- [ ] Separate confirmed decisions from open questions and proposed actions.
- [ ] Record defects in the project issue tracker with route, role, steps, expected result and observed result; remove personal or secret data.
- [ ] Update the milestone tracker only when work is actually implemented and verified.
- [ ] Schedule the next review around named evidence owners and pilot readiness gates.
- [ ] Do not distribute private staging credentials or private learner records with the deck.

### Decision/action log template

| ID | Decision or action | Owner | Due date | Evidence required | Status |
|---|---|---|---|---|---|
| 1 | Confirm pilot programme and cohort scope | To assign | To agree | Approved programme brief | Open |
| 2 | Nominate curriculum and safeguarding reviewers | To assign | To agree | Named reviewer acceptance | Open |
| 3 | Validate partner and publication source records | To assign | To agree | Source/evidence register | Open |
| 4 | Agree climate data sources and release authority | To assign | To agree | Data/licence and approval policy | Open |
| 5 | Confirm identity and learner onboarding requirements | To assign | To agree | Accepted sign-in/invitation test | Open |

## 10. Presenter assets and related documentation

- [Founder demonstration and handover](../FOUNDER_DEMONSTRATION.md)
- [Seven-minute demo runbook](DEMO_RUNBOOK_7_MIN.md)
- [Leadership presentation brief](PRESENTATION_BRIEF_28_NOV_2026.md)
- [Platform tutorial guide](../PLATFORM_TUTORIAL_GUIDE.md)
- [Learning management operations](../operations/learning-management.md)
- [Product readiness index](../PRODUCT_READINESS_INDEX.md)

**Presentation integrity rule:** the live environment is the source of truth. Slides, screenshots and scripts are aids; they do not prove that a workflow is currently deployed, accepted or scientifically validated.
