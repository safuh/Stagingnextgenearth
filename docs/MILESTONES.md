# NextGen for Earth Platform — Delivery Milestones

A checkbox means the acceptance criterion has been implemented and verified.
Do not mark work complete solely because code has been written.

## Product scope

Build a complete organisational digital platform with four dedicated portal
experiences:

1. researchers;
2. youth and volunteers;
3. administrators; and
4. institutional partners.

Research and climate intelligence are the leading product priority, supported by
programme/project management, learning and mentorship, community operations,
environmental monitoring, and institutional reporting.

The platform is a modular monolith initially. FastAPI owns the application API,
PostgreSQL/PostGIS owns transactional and geospatial persistence, and Next.js
provides the public website and authenticated portal experiences.

## Foundation — inherited and retained

**Status: inherited from the backend foundation; previously verified.**

- [x] FastAPI application factory and Pydantic Settings.
- [x] Async SQLAlchemy 2.x persistence and Alembic.
- [x] PostgreSQL and SQLite development support.
- [x] Optional password/JWT authentication primitives and refresh-token rotation.
- [x] Docker and explicit migration deployment contract.
- [x] Existing lint, type-check and test workflows.

These foundation checks must continue passing as product code is added.

## M1 — Product data foundation

**Status: implemented on feature branch; CI verification passed on Python 3.11, 3.12 and 3.13.**

- [x] Organisation and tenant ownership model.
- [x] Organisation-scoped memberships and initial portal role vocabulary.
- [x] Programme lifecycle model.
- [x] Project model with programme linkage and geography.
- [x] Research study model with lead researcher and ethics reference.
- [x] Climate observation model with source, unit, timestamp, coordinates and quality status.
- [x] Alembic migration for the initial product domain.
- [x] Model persistence test.
- [x] Run lint, type checks and full tests across Python 3.11, 3.12 and 3.13.
- [x] Review tenant-boundary and role-policy design before exposing endpoints.
- [x] Verify migration upgrade/downgrade against PostgreSQL (CI integration test runs upgrade, schema assertions, downgrade to base and re-upgrade against PostgreSQL 17).

## M2 — Identity, access control and organisation workflows

- [x] Connect login/registration composition to explicit runtime JWT settings.
- [x] Access-token authentication dependency with persisted-account validation.
- [x] Organisation-scoped membership checks and initial programme role enforcement.
- [x] Organisation creation with atomic creator-to-admin membership.
- [x] Membership-scoped organisation, programme and project discovery.
- [x] Existing-account membership invitation and invitee-only acceptance.
- [x] Cross-organisation access denial and initial role-escalation tests.
- [x] Administrator-controlled membership role changes and suspension, with owner and last-admin safeguards.
- [x] Organisation ownership transfer with atomic owner/admin hand-off and former-owner access retention.
- [x] Append-only organisation audit events for membership role/status changes and ownership transfers.
- [ ] Complete production account lifecycle acceptance, broader security audit coverage and distributed rate limiting/abuse protection. M173 implements the invitation, verification, recovery, email-change, Google OIDC and session-revocation flows; production provider configuration and live acceptance remain open.
- [ ] Distributed rate limiting and abuse protection at the trusted ingress/API gateway. The current process-local limiter is a first layer only.
- [x] Initial security tests for cross-organisation access and role escalation.

## M3 — Programme and project operations

- [x] Programme and project APIs with explicit tenant-scoped persistence, role checks and validated parent relationships; service/repository extraction remains a refactoring opportunity.
- [x] Activities, deliverables, volunteer allocations and activity lifecycle transitions.
- [x] Programme goals, milestone checkpoints and general assignments with tenant-scoped visibility, active-member assignment, and guarded lifecycle transitions.
- [x] Volunteer and ambassador applications, approval and activity allocation.
- [x] Aggregate school, community, youth-group and institutional participation records (no child-level PII).
- [x] HTTPS evidence-reference submission and manager approval/revision workflow for programme deliverables; private file upload attachments remain a follow-on.
- [x] Programme indicator definitions, append-only period measurements and latest-value progress reporting.

## M4 — Research workspace

- [x] Initial tenant-scoped study creation and discovery endpoints.
- [x] Initial tenant-scoped research dataset registry with metadata and data dictionaries.
- [x] Dataset access classifications and owner/admin visibility for restricted metadata.
- [x] Dataset submission and independent approval/rejection workflow with audit fields.
- [x] Owner correction and resubmission workflow for rejected datasets.
- [x] Append-only dataset review history retained across resubmissions.
- [x] Researcher profiles with private-by-default visibility and organisation-scoped sharing.
- [x] Study collaborator invitations, acceptance, revocation and role-scoped dataset access.
- [x] Study proposal submission, independent review decisions and append-only review history.
- [x] Proposal revision lineage with immutable prior versions and independent review of resubmissions.
- [x] Study milestones with active-member assignments, due dates, lifecycle states and progress tracking.
- [x] Append-only milestone change history recording actors, changed fields and before/after values.
- [x] Versioned research protocols and independent protocol review.
- [x] Append-only ethics committee decisions linked to approved protocol versions.
- [x] Dataset registry, metadata, data dictionaries and access classifications.
- [x] Study publication registry with validated DOI, ORCID and OpenAlex identifiers.
- [x] OpenAlex metadata lookup preview with bounded HTTP requests and identifier validation.
- [x] Explicit OpenAlex import with append-only provider provenance and metadata snapshot hash.
- [x] Controlled publication metadata refresh with field-level preview, explicit selection and protection for researcher-edited values.
- [x] Private object-storage adapter, constrained upload intents and authorised download grants.
- [x] Dataset file-version metadata schema with storage-key uniqueness, size constraints and scan/status state.
- [x] Optional ClamAV INSTREAM scanning; files remain quarantined unless a clean verdict is returned.
- [x] Trusted SHA-256 calculation from stored object bytes and clean/rejected state transition.
- [x] Bounded database-polled scanner worker with row locking, per-file commits and retry-safe quarantine on infrastructure failures.
- [x] Streaming object-storage reads and chunked ClamAV INSTREAM scanning with incremental SHA-256.
- [x] Executable scanner worker process with configurable polling and batch size.
- [x] Dedicated worker container/deployment manifest and production operational runbook (production Compose profiles validated in CI; operational runbook added).
- [x] Dataset file download access audit events.
- [x] Research exports and reproducible analysis hand-off.

## M5 — Climate and geospatial intelligence

- [x] PostGIS deployment and spatial migrations (PostgreSQL 17/PostGIS 3.5, geometry backfill, coordinate-sync trigger and GiST index; migration integration tests pass).
- [x] Provider-neutral climate ingestion contract, point/area request validation and provenance tracking.
- [x] NASA POWER daily point adapter for precipitation and 2 m air temperature, with UTC normalization and missing-value filtering.
- [x] CHIRPS v3 daily GeoTIFF adapter for point and bounding-box cell extraction, with variant, date-label, licence and raster provenance.
- [ ] Copernicus climate-data adapters.
- [ ] Administrative boundaries and geocoding strategy.
- [x] Spatial and temporal query APIs (tenant-scoped WGS84 bounding-box and time filters with bounded pagination).
- [x] Initial independent review workflow for field-observation quality status.
- [ ] Quality assurance, missing-data handling and unit normalisation (conservative conversions and broad-range screening are integrated into provider persistence with original-value provenance; tenant-scoped status/variable summaries, bounded flagged-observation reports and daily station coverage reports are implemented; coverage uses an explicit report-only/no-imputation policy; descriptive statistics preserve missingness; dashboard presentation and configurable domain-specific thresholds remain).
- [ ] Research-grade statistical and geospatial analysis pipelines (tested descriptive statistics primitive, tenant-scoped bounded unit-grouped analysis API, spatial bounding-box query, screening-flag report and station coverage report with interactive workspace panels implemented; inferential methods, spatial interpolation and spatial/temporal dependence methods remain).
- [x] Interactive tenant-scoped climate workspace for descriptive verified/pending analysis, WGS84 bounding-box observation queries, bounded screening-flag review and station daily-coverage reports, with unit-separated statistics and explicit scan-limit/no-imputation/provisional-data messaging.
- [ ] Uncertainty, model limitations and data lineage shown in outputs.

## M6 — Public website and four portals

- [x] Responsive Next.js public landing page, four portal entry points, API-backed sign-in and authenticated organisation workspace with server-filtered membership discovery, programme listing and published-course listing.
- [x] Learner course detail, ordered module/lesson curriculum, course application, lesson completion and progress tracking.
- [x] Learner assessment instructions and submission workflow, gated by approved enrolment.
- [x] Staff learning operations workspace for course/module/lesson authoring, publishing, application decisions, assessment creation/evaluation, mentorship assignment and attendance recording/reporting.
- [x] Researcher portal foundations (organisation-scoped study and dataset registry, metadata correction, independent review, file-version upload/scanning, and interactive descriptive, spatial-query, screening and station-coverage climate workflows; basemap visualisation and inferential workflows remain).
- [x] Youth and volunteer portal foundations: personal dashboard, caller-scoped application/allocation history, and volunteer/ambassador programme applications for active youth-volunteer members (manager approval remains tenant- and role-scoped).
- [x] Administrator portal foundations: tenant-scoped membership directory, role/status controls, invitation creation, ownership transfer and governance audit history. Production BFF session handling and broader organisation settings remain.
- [x] Institutional partner portal foundation: read-only programme indicator and privacy-filtered aggregate participation reporting; donor document exchange, grant/budget workflows and report exports remain.
- [x] Shared design system, responsive layouts and accessible navigation.
- [x] Caller-scoped membership-role endpoint and role-aware workspace navigation (server API remains the authorization boundary).
- [x] Core researcher, youth/volunteer, administrator and institutional-partner dashboards with role-aware navigation and their primary MVP workflows; advanced organisation settings, donor/grant operations and deeper researcher analysis remain.
- [x] Typed API client, authenticated requests, same-origin BFF with HttpOnly access/refresh cookies, refresh rotation, session restoration and sign-out, plus user-visible loading/error states.
- [x] Separate learner self-registration and staff/partner identity registration journeys on the shared authentication service; public registration never grants organisation roles.
- [x] Public learner course applications without pre-existing membership, with approval-created learner membership and caller-scoped application status.
- [x] Public organisation identity endpoint so learner application history loads even when no course is currently published.
- [x] Staff and partner invitation acceptance bound to the invited account; staff membership alone does not grant access to learner curriculum without an approved enrollment.
- [x] Authenticated self-service password change with current-password verification, Argon2 rehashing, and revocation of all outstanding refresh sessions; immediate access-JWT revocation via a persisted password-change timestamp and high-resolution issuance claim; verified email recovery remains an explicit launch follow-up.

## M7 — Organisation directory, integrations and organisational intelligence

**Implemented on the feature branch; full CI and local PostgreSQL verification remain pending.**

- [x] Independent organisation-person profiles, separate from portal login accounts.
- [x] Multiple concurrent positions and person classifications, including founder.
- [x] Tenant-scoped directory create/list/update and audit-history APIs.
- [x] Pending/private defaults, explicit verification and publication controls.
- [x] Public people feed restricted to active, verified, explicitly public profiles.
- [x] Directory administration UI for creating, editing, reviewing, publishing and archiving profiles.
- [x] Regression tests for moderation, non-admin denial, tenant isolation and audit events.
- [x] Idempotent website seed loader for people, partners, four programme records, four programme areas, three training tracks, fundraising initiatives, research areas, impact claims and all 12 currently listed publications.
- [x] Founder and executive organisation roles with administration access; only the organisation owner can grant elevated roles.
- [x] Existing-account employee and volunteer membership invitation with acceptance before activation.
- [x] Institutional partner registry, verification, visibility controls and programme relationships.
- [x] Public CMS with draft, review, approved, published and archived transitions plus approval provenance.
- [x] Public partner and CMS feeds use reduced schemas that omit moderation and internal source metadata.
- [x] Public volunteer/ambassador expression-of-interest flow and administration review queue.
- [x] Volunteer approval requires a recorded safeguarding and any required guardian-consent confirmation.
- [x] New-candidate employee application workflow, including candidate status history,
      withdrawal and secure employee onboarding after independent approval.
- [ ] Automated invitation notifications.
- [x] Append-only partner/CMS audit-event history with tenant-scoped admin read endpoints; partner-contact consent workflows remain.
- [ ] KoboToolbox/ODK field data integration.
- [ ] Email and calendar notifications.
- [ ] Zoom/meeting integration where required.
- [ ] M-Pesa and approved international donation providers.
- [ ] Grant, budget and donor reporting.
- [ ] Impact verification and indicator dashboards.
- [ ] CSV/XLSX/PDF exports with access controls.

## M8 — Production readiness

- [x] PostgreSQL/PostGIS integration and migration CI (PostgreSQL 17/PostGIS 3.5 service; migration upgrade, schema assertions, downgrade and re-upgrade are exercised).
- [ ] API integration suite and frontend BFF policy unit tests run in CI; browser end-to-end coverage and broader interaction tests remain.
- [ ] Security review, privacy impact assessment and safeguarding review.
- [x] Documented PostgreSQL logical backup procedure, archive validation, checksum and isolated restore-drill procedure; scheduled/off-site execution, object-storage recovery, retention approval and a successful production-like restore drill remain pending.
- [ ] Observability, alerting and operational runbooks.
- [ ] Deployment environments, secrets management and disaster recovery.
- [ ] Stakeholder acceptance testing with representative portal users.

## Architectural constraints

- Keep a modular monolith until independently scaling or deploying a module is justified.
- Every tenant-owned record must be authorised by organisation membership in the backend.
- Frontend visibility is not an access-control boundary.
- Do not store participant-level health or child data in public datasets.
- Treat climate observations as provenance-bearing measurements; ingestion does not imply verification.
- Do not claim environmental outcomes from activity counts alone.
- Run migrations as explicit release operations, never in every API worker.

### Dataset file storage increment

- [x] S3-compatible private storage adapter with constrained, expiring upload forms.
- [x] Tenant- and owner-scoped upload-intent and completion endpoints.
- [x] Verify uploaded object size and media type against the upload intent.
- [x] Quarantine accepted uploads; file metadata endpoints do not disclose object keys.
- [x] Optional ClamAV scanner integration with fail-closed quarantine on scanner errors.
- [x] Trusted SHA-256 calculation from stored bytes and clean/rejected state transition.
- [x] Database-polled asynchronous scanning worker for quarantined file versions.
- [x] Streaming worker transport and incremental file hashing.
- [x] Standalone scanner process entry point.
- [x] Dedicated worker deployment manifest and production operational runbook (production Compose profiles validated in CI; operational runbook added).
- [x] Five-minute authorised download URLs restricted to clean files and permitted organisation members.
- [x] Append-only audit event for each download URL issuance.

### M4 reproducible analysis hand-off

- [x] Approved-dataset export manifests with stable SHA-256 fingerprints.
- [x] Immutable analysis-run provenance for exact clean input versions, software,
      configuration, parameters, random seed and output checksum metadata.
- [x] Regression tests for export manifests and analysis-run lineage.

### Learning management MVP

- [x] Tenant-scoped courses, modules, lessons and publish lifecycle.
- [x] Learner applications, approval and registration.
- [x] Public learner account registration, published-course application, approval-created membership, and approved-enrollment gates on curriculum, assessments, resources and progress.
- [x] Assessment definitions, submissions and staff evaluation.
- [x] Mentor assignments, workshop attendance and learning resource metadata.
- [x] Lesson completion, assessment-derived progress and verifiable certificates.
- [x] Staff-only, tenant-scoped enrollment queue, assessment catalogue/submission review, mentorship and attendance reporting APIs; assessment configuration remains withheld from learner responses.
- [x] Staff learning operations UI for course authoring, enrollment decisions, assessment evaluation, mentorship assignment and attendance recording, using an authorised minimal member directory rather than free-form identity entry.
- [x] Institutional-partner portal backed by a dedicated role-enforced reporting API, tenant-scoped indicator summaries and minimum-cohort suppression.
- [ ] Automated quiz execution, learner notifications, certificate PDF rendering,
      safeguarding/guardian consent and dedicated role-specific portal dashboards.
- [x] Learner-owned mentorship and attendance history endpoints and workspace panels (identity is derived from the authenticated principal and records are tenant-scoped).


### M72 — Regression coverage for all adverse ethics outcomes

- [x] Exercise both `revisions_required` and `rejected` committee decisions against an active study.
- [x] Verify each adverse outcome pauses the study and records the matching decision in the governance audit trail.
- [x] Keep the same lifecycle setup and assertions parameterised to prevent decision-path drift.


### M73 — Auditable ethics clearance for study activation

- [x] Record the exact approved protocol version used to authorise study activation or resumption.
- [x] Include the ethics review event, independent reviewer, decision and committee reference in the lifecycle audit event.
- [x] Verify that adverse ethics decisions require a subsequent affirmative committee decision before a paused study can resume.


### M74 — Reject new ethics decisions for superseded protocols

- [x] Require committee decisions to reference the study's latest protocol version.
- [x] Reject stale-version ethics submissions with HTTP 409 while retaining historical decisions for audit.
- [x] Add lifecycle regression coverage proving an earlier approved version cannot receive a new decision after amendment.


### M75 — Research ethics and protocol oversight snapshot

- [x] Add a leadership-only, tenant-scoped research governance overview endpoint.
- [x] Summarise the latest protocol version, independent protocol decision, current-version ethics decision, reviewer and committee reference without exposing review notes.
- [x] Distinguish pending protocol review, required ethics clearance, adverse ethics outcomes and studies paused pending committee clearance.
- [x] Integrate governance indicators and per-study status into the founder/executive overview.
- [x] Keep superseded ethics decisions historical; they never count as current clearance.


### M76 — Exportable research governance oversight

- [x] Add a leadership-only CSV export of the latest protocol and ethics clearance snapshot.
- [x] Include study status, attention state, protocol review, ethics decision, reviewer and committee reference.
- [x] Apply spreadsheet formula-injection protection, UTF-8 BOM, bounded output, no-store caching and truncation metadata.
- [x] Add an export action to the founder/executive overview.
- [x] Verify role restrictions and export response metadata in integration tests.


## M77 — Enforce study-level evidence ledger access

- Require an effective study role before returning the study evidence ledger or its CSV export; organisation membership alone is insufficient.
- Keep restricted dataset metadata behind the same effective study-membership boundary used by the dataset registry.
- Keep analysis provenance linked only to datasets visible in the caller's evidence inventory.
- Add regression coverage for denied study access on both JSON and CSV routes.


## M78 — Research evidence workspace request isolation

- Guard evidence-ledger loads and CSV downloads against stale responses after organisation or study selection changes.
- Prevent older concurrent requests from overwriting a newer ledger or triggering a download for a previously selected study.
- Reset in-flight evidence workspace state when the organisation context changes.


## M79 — Candidate employment application self-service

- [x] Let authenticated candidates view their own application history without exposing applicant identifiers.
- [x] Allow candidates to withdraw only their own pending application; preserve the review record.
- [x] Permit a fresh application after withdrawal or rejection while enforcing one pending application per candidate and organisation.
- [x] Add a public careers-page flow for sign-in, application status, withdrawal and history.
- [x] Cover tenant ownership, duplicate submissions, withdrawal and resubmission in API tests.


## M80 — Automated learning quiz execution

- [x] Validate bounded multiple-choice quiz configuration, unique question/option identifiers and answer-key integrity.
- [x] Expose learner-safe quiz prompts and options without returning correct answers.
- [x] Enforce approved enrolment, published-course access, exact answer coverage and assessment deadlines.
- [x] Score weighted responses server-side and persist the immutable learner attempt result.
- [x] Prevent generic submission and manual staff re-scoring from bypassing automated quiz rules.
- [x] Cover answer-key secrecy, malformed answers, weighted scoring, pass thresholds and re-scoring denial.

## M81 — Authentication abuse controls

- [x] Add configurable fixed-window limits for login, registration, refresh and logout.
- [x] Return generic 429 responses with retry guidance and rate-limit headers.
- [x] Bound in-process client tracking and avoid trusting spoofable forwarding headers.
- [x] Add regression coverage for threshold enforcement and authentication no-cache headers.
- [x] Document the single-process limitation and mandatory shared ingress controls for production replicas.


## M82 — Downloadable verifiable learning certificates

- [x] Generate landscape A4 PDF certificates with course, organisation, issue date and credential number.
- [x] Include a QR code and public verification URL, configurable through `PUBLIC_BASE_URL`.
- [x] Restrict downloads to the learner who earned the credential or authorised learning managers.
- [x] Deny downloads for revoked certificates and return private no-store PDF responses.
- [x] Surface certificate download links in the learner classroom and support QR deep-link verification.
- [x] Cover PDF generation, ownership, manager access, revoked credentials and progress metadata.


## M83 — ODK Central field-data ingestion bridge

- Added a tenant-authorised ODK Central JSON import endpoint with explicit field mapping and a 100-submission batch bound.
- Added idempotency on organisation + form + ODK instance ID, with duplicate counts.
- Validates timezone-aware timestamps, finite measurements, coordinate ranges, and optional same-tenant project/study links.
- Imported records enter the climate evidence ledger as pending; independent review remains mandatory.
- Raw survey payloads are not retained; only mapped scientific fields and source identifiers are stored.
- Added a tenant-scoped ODK integration status endpoint and operational mapping documentation.
- This is the ingestion bridge, not yet a background ODK Central poller/webhook subscription; credentials and pagination belong in a trusted worker.

## M84 — Secure ODK Central connections and automated synchronisation

- Added an organisation-scoped Central connection record with encrypted-at-rest credentials, project ID, enablement and per-form mappings.
- Added admin/founder/executive connection configuration, metadata-only retrieval, connection testing, form discovery and revocation endpoints.
- Added a dedicated Fernet encryption key setting; credentials are never returned to clients.
- Added the scheduled ODK Central worker using Central session authentication and OData submission feeds.
- Added same-origin pagination validation, bounded page size and per-form polling limits.
- Added durable sync-run history, last-run status, persisted per-form continuation cursors and duplicate-safe climate-evidence imports.
- Added local and production Compose worker profiles and operating instructions. Imported records remain pending independent climate review.
- Operate one worker replica until distributed scheduling and operational alerting are established.

## M85 — ODK field-operations acceptance and reliability (in progress)

- Validate against a dedicated ODK Central test project with representative forms, submissions, pagination and credential rotation.
- [x] Add operational alerts for repeated sync failures, stale cursors and disabled/expired Central accounts.
- [x] Add a transactional key-rotation procedure that preserves/re-encrypts existing connection credentials.
- Keep imported observations pending until the independent climate-review workflow approves them.

## M86 — Staging and release readiness hardening (in progress)

- Added a non-destructive Docker smoke test using an isolated Compose project, PostgreSQL 17/PostGIS, and a configurable host port; it never removes database volumes.
- Added production environment validation for HTTPS, PostgreSQL, non-placeholder JWT/database secrets, and valid ODK Fernet keys when the ODK profile is enabled.
- Added regression tests for valid and invalid production environment configurations.
- Updated the production deployment script to validate the exact environment file, check Compose interpolation, apply migrations once and report service logs on failed readiness.
- Added founder demo and staging acceptance guidance covering governance, learning, ODK, climate, CMS, funding and security.
- Verified locally: backend suite 246 passed / 4 skipped; ODK and production-environment regression set 9 passed; Ruff and Mypy passed.
- Verified locally: frontend typecheck, ESLint and 5 unit tests passed; Next.js production build generated all 25 static pages and completed standalone tracing.
- Verified local, production, ODK and scanning Compose configurations; the ODK profile activates `odk-sync`.
- Verified the Docker smoke against PostgreSQL 17/PostGIS: API and database containers started, migrations `0001` through `0060` applied, and liveness/readiness both returned HTTP 200. Containers/network were removed; the named smoke database volume was retained.
- Remaining production acceptance: a real ODK Central test-project sync and credential/key-rotation rehearsal, verified backup/restore, production monitoring/alerting, HTTPS/CORS review and data-protection/operational sign-off.
- Do not declare production launch-ready until the remaining operational prerequisites are evidenced.


## M87 — Funding and grant management (implemented; local verification passed)

- [x] Add tenant-scoped funding opportunities and grant/award records with donor/funder details.
- [x] Track budget lines, pledges, commitments, expenditure, restrictions and reporting deadlines.
- [x] Enforce award/budget ceilings, tenant-safe references, administrator-only access and append-only audit events.
- [x] Provide per-award funding summaries and formula-safe private CSV export without cross-currency aggregation.
- [x] Add an administrator funding workspace for opportunity/award creation, budget allocation and ledger entry.
- [x] Explicitly exclude payment processing, checkout, card capture, bank integrations, transfers and payment-provider APIs.
- [x] Backend suite: 247 passed, 4 skipped; funding-specific regression rerun after audit-action correction.
- [x] Ruff and Mypy passed (87 source files); `git diff --check` passed.
- [x] Frontend typecheck, ESLint and 5 unit tests passed; Next.js production build generated all 26 routes/pages.
- [x] PostgreSQL 17/PostGIS Docker smoke passed: API liveness/readiness returned HTTP 200 and migration head reached `0061_funding_register`.
- [x] Migration rollback from `0061_funding_register` to `0060_odk_form_cursors` and re-upgrade to `0061_funding_register` both succeeded.
- Remaining external acceptance: validate funding workflows with the founder/finance owner, real ODK Central test-project sync, production backup/restore, monitoring/alerting, HTTPS/CORS review and data-protection sign-off.


## M88 — ODK operational reliability and credential rotation (implemented; external acceptance pending)

- [x] Add a manager-only ODK operations endpoint for stale workers/cursors, repeated failures, disabled connections and Central 401/403 access failures.
- [x] Classify Central HTTP failures without persisting response bodies, credentials, request URLs or submission contents.
- [x] Surface actionable operational alerts in the ODK research workspace.
- [x] Add transactional Fernet key rotation with dry-run verification and all-or-nothing rollback on undecryptable credentials.
- [x] Document local and production key-rotation sequencing, worker shutdown, backup and post-rotation verification.
- [x] ODK regression set: 12 passed; the strengthened all-or-nothing key-rotation tests re-ran separately (3 passed).
- [x] Ruff and Mypy passed (88 source files); `git diff --check` passed.
- [x] Frontend typecheck, ESLint and 5 unit tests passed; Next.js production build generated all 26 routes/pages.
- [ ] Validate form discovery, a real submission sync, pagination recovery, duplicate handling and credential rotation against the organisation's dedicated ODK Central test project.
- [ ] Confirm staging alert visibility and agree an external notification/incident owner.


## M93 — Local ODK Central without a work mailbox (implemented; live execution pending)

- [x] Add a reproducible helper to clone and configure the official ODK Central stable stack locally with self-signed TLS and non-conflicting host ports.
- [x] Add CLI-based local administrator bootstrap using the reserved `@example.test` login; the documented Central CLI flow sets the password directly and does not require an invitation or password-reset mailbox.
- [x] Add an explicit local-only TLS verification override for self-signed Central; reject insecure TLS configuration in production and reject the override for non-local Central hostnames.
- [x] Add CI shell syntax checks and regression tests for local-only TLS policy.
- [ ] Run the Central stack on the development workstation, create the local project and synthetic form, and validate login, project discovery, OData pagination and one full NextGen sync.
- [ ] Keep hosted/staging Central acceptance separate; it still requires a real domain, trusted TLS and a real operational mailbox for account verification and recovery.

## M94 — Reproducible ODK climate-observation demo (assets implemented; live Central acceptance pending)

- [x] Add a Central-uploadable XLSForm with climate variable, numeric value/unit, timestamp, decimal WGS84 coordinates and non-personal site code.
- [x] Add synthetic OData submission fixtures aligned to the worker field contract and ODK __id identifier.
- [x] Document local project creation, draft preview/publication, least-privilege integration identity, field mapping, sync, duplicate suppression, pending review and credential revocation.
- [x] Add an asset validator and execute it in the operations-scripts CI job.
- [ ] Run local Central, upload and publish the form, submit synthetic records, and verify full NextGen sync and second-run idempotency.
- [ ] Keep hosted/staging acceptance separate until trusted TLS, operational email and a dedicated non-production Central project are available.


## M95 — ODK row-level validation and durable import diagnostics

- [x] Validate each ODK submission in an isolated database savepoint so malformed rows do not roll back valid neighbours.
- [x] Validate timezone-aware ISO timestamps, finite numeric readings, WGS84 coordinate bounds, and organisation-scoped project/study mappings.
- [x] Keep raw submission content and credential material out of diagnostic summaries.
- [x] Persist rejected-row counts in ODK sync history and expose them in the research ODK workspace.
- [x] Test mixed valid/invalid pages, cursor continuation, and replay deduplication.
- [ ] Complete the full ODK integration regression suite and GitHub CI matrix.
- [ ] Verify the same behaviour against a running local ODK Central project; Docker image availability and live Central acceptance remain external prerequisites.

## M96 — ODK source revision and deletion provenance

- [x] Capture ODK Central `__system.updatedAt`, `reviewState` and `deletedAt` metadata on imported climate observations without storing raw submission payloads.
- [x] Detect changed source revisions on replay and flag them for reviewer reconciliation instead of overwriting scientific measurements or existing human verification decisions.
- [x] Preserve source-deletion evidence and mark it as requiring reviewer reconciliation; never silently delete the NextGen observation.
- [x] Add regression coverage for revised source records, verified-record preservation and deletion metadata extraction.
- [ ] Complete full CI and validate lifecycle metadata against the locally running ODK Central stack; Central version and actual form behaviour remain external acceptance checks.


## M121 — Substantive four-track learning curriculum pilot (implemented and deployed; organisational review pending)

- [x] Add four pilot tracks: research methods, climate and health, youth climate stewardship, and Indigenous/community knowledge governance.
- [x] Add eight modules and 26 substantive lessons, including one additional applied lesson in each of the research and healthcare tracks.
- [x] Include learning outcomes, core concepts, applied practice, self-checks and official further-reading links.
- [x] Add four formative quizzes with four questions each and a 70% pass mark.
- [x] Update the idempotent demo seed to refresh managed course, module, lesson, source-link and quiz content.
- [x] Improve the learner classroom with course overview, lesson counts, guided minutes, module completion and responsive lesson cards.
- [x] Add seed idempotency/content assertions and learner curriculum API coverage.
- [x] Update the founder presentation, short pitch, seven-minute demo runbook, curriculum blueprint, product status and agent guidance.
- [x] Python 3.11/3.12/3.13 quality, web, geospatial and operations/container CI passed on PR #119.
- [x] Merge PR #119; Render web and API deployments both report `live` at merge commit `f0b31989365fb5859fabfc28a1b10b3c95b5f517`.
- [x] Render API startup log confirms the four-course curriculum seed completed; API health checks return HTTP 200.
- [ ] Complete subject-matter, clinical, research, safeguarding, accessibility and community-lead review before live cohort delivery.
- [ ] Run an authenticated browser acceptance pass for enrolment, classroom content, quiz submission, progress and certificate wording.

The pilot is not an accredited qualification, clinical protocol, ethics approval or substitute for local safeguarding procedures. The original M121 seed refreshed managed demo lesson and quiz content. M168 replaces that behaviour with a non-destructive bootstrap: create missing published courses and private authoring drafts only, preserving existing staff-authored course, module, lesson and assessment content on reruns. M168 merged as `ceaa2293` and is live on both Render services; the API startup log confirms four staff authoring drafts were seeded. Authenticated browser acceptance of editing and public/private separation remains pending.


## M140 — Institutional-partner reporting resilience (implementation in review)

- [x] Isolate per-programme reporting failures so one unavailable report does not hide successful programme reports.
- [x] Distinguish report loading, unavailable and empty states in the partner workspace.
- [x] Describe the cross-period aggregate as a sum of reported cohort counts, not unique participants.
- [x] Preserve server-side institutional-partner authorization and the minimum cohort disclosure threshold.
- [ ] Frontend typecheck, lint, unit/build checks and CI pass.
- [ ] Deploy the merged commit to Render staging.
- [ ] Complete authenticated partner browser acceptance with both successful and unavailable programme reports.


## M143 — Learner roster, cohort assignment and batch review (merged; staging deployed)

- [x] Add bounded, tenant-scoped bulk application decisions with per-learner results.
- [x] Add a searchable course roster and lifecycle-status filters to the staff workspace.
- [x] Add explicit confirmation before batch decisions and display partial failures.
- [x] Batch large rosters into requests of at most 100 learners.
- [x] Add cohort/intake data model, assignment and transfers.
- [x] Add learner detail/history and privacy-safe roster references.
- [x] Add regression tests for partial success, duplicate IDs and role boundaries.
- [x] Full CI, merge and staging deployment.
- [ ] Authenticated browser acceptance and safeguarding/consent readiness.


## M145 — Deduplicated learning progress and outcomes (merged; staging deployed)

- [x] Distinguish unique learners from course-enrolment counts in programme and organisation outcomes.
- [x] Calculate average progress with one equal-weight contribution per learner across the reporting scope.
- [x] Label programme dashboards with separate unique learner and enrolment metrics.
- [x] Include both denominators in programme and portfolio CSV exports.
- [x] Document metric definitions and add API/export regression assertions.
- [x] Full CI passes and merge.
- [x] Deploy to staging.
- [ ] Authenticated dashboard and export acceptance.
- [ ] Add cohort-aware timelines, transparent at-risk rules and facilitator interventions (tracked in #167).


## M149 — Learner-level progress detail (merged; staging deployed)

- [x] Add tenant-scoped, course-scoped staff detail API for an individual enrolment.
- [x] Include ordered lesson completion timestamps, assessment attempts/evaluations, attendance and mentee-side mentorship records.
- [x] Enforce learning-management role and 404 isolation for missing enrolments.
- [x] Add on-demand expandable learner activity panel to the admin roster.
- [x] Add API regression coverage for activity and role boundaries.
- [x] Full CI passes, merge and deploy.
- [ ] Authenticated staging acceptance of roster search and learner detail.

## M144 — Curriculum draft authoring controls (merged; staging deployed)

- [x] Add tenant-scoped course metadata editing for draft courses.
- [x] Add module title, description and ordering edits while the parent course is draft.
- [x] Add lesson content, resource, duration and ordering edits while the parent course is draft.
- [x] Reject edits to published or archived curriculum to protect currently delivered content.
- [x] Reject empty patches, null required fields and duplicate ordering positions.
- [x] Add lifecycle regression coverage and operational documentation.
- [x] Add draft editing controls to the learning admin interface.
- [x] Full CI matrix passes, merge and deploy to Render staging.
- [ ] Complete authenticated browser acceptance.

## M160 — Tenant-scoped cohorts and intake foundation (merged; staging deployed)

- [x] Add tenant-scoped programme cohorts with unique organisation code, dates, capacity and lifecycle status.
- [x] Add nullable cohort assignment to course enrolments without changing existing enrolments.
- [x] Add create/list/update APIs with tenant and programme ownership validation.
- [x] Add course-enrolment cohort assignment and transfer/unassignment with audit events.
- [x] Count cohort capacity by distinct learner, not enrolment rows.
- [x] Expose the learner's own cohort in the personal enrolment response.
- [x] Add staff cohort creation, opening, roster assignment and cohort filtering controls.
- [x] Keep live cohort activation blocked pending safeguarding and consent readiness.
- [x] Add migration, tenant/capacity/lifecycle regression tests and operations documentation.
- [x] Full CI, merge and staging deployment.
- [ ] Authenticated staging browser acceptance with realistic synthetic cohorts.

## M168 — Non-destructive curriculum authoring drafts (merged; staging deployed)

- [x] Preserve existing published course metadata, modules, lessons, resources, ordering and assessments during demo seed reruns.
- [x] Create one private, staff-editable authoring draft for each of the four published pilot tracks when absent.
- [x] Create four draft programme intake fixtures, one per programme, with capacity/date metadata and no implied live activation.
- [x] Populate each authoring draft with the complete ordered module/lesson structure and formative quiz configuration.
- [x] Preserve staff-authored changes in both published courses and authoring drafts on subsequent seed runs.
- [x] Default the learning-admin workspace to a draft course and show published/draft pathway, intake, module and lesson counts.
- [x] Keep public curriculum discovery limited to published courses.
- [x] Update curriculum, operations, founder presentation and demo runbook documentation for 28 modules / 86 lessons and the draft/published boundary.
- [x] Add regression coverage for non-destructive seed reruns, draft cohort fixtures and production settings tests that explicitly disable local DEBUG.
- [x] Focused backend tests, Ruff, mypy and web typecheck/lint/unit/build checks pass on the final M168 head.
- [x] All six GitHub PR checks pass and the reviewed commit is merged into staging as `ceaa2293`.
- [x] Both Render services deploy the merge SHA; the public catalogue is verified at 4 courses / 28 modules / 86 lessons and public discovery remains published-only.
- [ ] Authenticated learning-admin browser acceptance verifies draft editing, published read-only state and the four staff-only authoring copies.


## M170 — Learner risk review and facilitator interventions (merged; staging deployed)

- [x] Cohort-scoped inactivity, absence-window and overdue-assessment thresholds with validation.
- [x] Advisory risk signals distinguish `at_risk`, `clear` and `insufficient_data`; missing activity is not treated as disengagement.
- [x] Tenant-scoped cohort and programme risk-review API responses.
- [x] Staff-owned intervention lifecycle, owner validation, due dates, resolution notes and organisation audit events.
- [x] Dedicated staff workspace route for cohort evidence review and follow-up management.
- [x] Integration test covers insufficient-data states, current activity, repeated absences, overdue assessments, owner validation, follow-up lifecycle, terminal-state enforcement and tenant isolation.
- [x] Local focused lifecycle test, Ruff and mypy (91 files) pass.
- [x] Frontend typecheck, lint (0 errors), 17 frontend unit tests and production build pass.
- [x] All six GitHub CI jobs pass; PR #170 merged as `407c3a6`.
- [x] Both Render services are live on the merge SHA; API logs confirm migration `0068_learning_interventions`.
- [x] Public API and homepage/research/climate/learners/interventions routes return HTTP 200; curriculum verified at 4 courses / 28 modules / 86 lessons.
- [ ] Authenticated facilitator browser acceptance, learner denial and cross-tenant denial.

## M171 — Self-service organisation creation and first-run onboarding (merged; staging deployed)

- [x] Existing tenant-creation API contract verified: organisation, initial active admin membership and duplicate-slug conflict handling.
- [x] Add organisation creation workspace with slug suggestion, country and description fields, recoverable conflicts and first-run checklist.
- [x] Add no-organisation empty-state CTA and create-another-organisation navigation.
- [x] Preserve selected organisation context across workspace, administration and research routes.
- [x] Add append-only `organization.created` audit action in the same transaction as tenant and initial admin membership.
- [x] Add migration `0069_organization_creation_audit` and API regression assertions.
- [x] Add operator runbook at `docs/operations/organisation-onboarding.md`.
- [x] Ruff, mypy, frontend typecheck/lint/tests/build, focused API tests and disposable PostgreSQL/PostGIS migration pass.
- [x] All six GitHub CI jobs pass; PR #172 merged as `ef67959a`.
- [x] Both Render services are live on the merge SHA; API logs confirm migration 0069 and successful startup.
- [x] Live smoke checks pass for `/workspace/organisations/new`, workspace, administration, research and public routes.
- [ ] Authenticated browser acceptance for first/second tenant creation, invitation acceptance, organisation context and cross-tenant denial.

## M172 — Learner portal entry and staging demonstration journeys

**Status: merged and deployed to staging on 28 November 2026.**

- [x] Add a dedicated learner sign-in route at `/learners/sign-in`.
- [x] Keep `/learners` as public course discovery and the authenticated learner home; remove open self-registration from this journey and direct learners to invitation-led onboarding.
- [x] Add a staging-only seed gate requiring `LEARNING_DEMO_SEED_ENABLED=true` and `DEPLOYMENT_STAGE=staging` (or explicitly enabled non-production local development).
- [x] Grant the canonical organisation owner/admin a secondary learner role without replacing the primary admin role; create an approved in-progress Research Methods enrolment when none exists.
- [x] Create four reserved `.test` synthetic learner identities with completed progress in four different published curricula, all lesson completion records and explicitly synthetic assessment feedback.
- [x] Make demo account, membership, enrolment, completion and assessment seeding idempotent; never use real personal identities or reusable passwords for synthetic accounts.
- [x] Add regression coverage for owner dual-role access, four distinct completed journeys, progress and seed idempotency.
- [x] Update founder demonstration, developer and learner-operations documentation; update Notion learner, developer and organisation operations pages.
- [x] Focused seed/auth tests passed (4 tests); mypy passed (91 source files); frontend typecheck passed.
- [x] Complete focused backend learning/bootstrap/auth regression suite and required GitHub CI jobs.
- [x] Complete frontend lint, tests and production build.
- [x] Push branch, open PR #176, pass all required CI, merge and verify both Render services on merge SHA `0ebc2f8fe67b65b2bab17a97e8cd62292ad271ea`.
- [ ] Run final authenticated browser acceptance: owner/admin can enter both staff and learner portals; synthetic learners appear in cohort/course reporting; non-learners are denied; public discovery contains no synthetic identity or draft curriculum.

Synthetic `.test` learner identities have random undisclosed password hashes and are intentionally non-loginable. Use the actual owner/admin account for interactive learner portal testing. Never describe seeded progress as real programme outcomes.


## M173 — Identity lifecycle and secure onboarding

**Status: implementation, full local backend suite and PostgreSQL/PostGIS migration acceptance complete; CI, production provider configuration and live browser acceptance remain.**

- [x] Persist email-verification state and stable external provider identities.
- [x] Store only hashed one-time action tokens with expiry, consumption and revocation for invitations, verification, password recovery, email changes and Google OIDC state.
- [x] Add role-scoped, organisation-specific email invitations, resend/rotation, revocation and acceptance for new and existing accounts.
- [x] Require the existing password when an invitation targets an existing account; activate only the roles present in the invitation.
- [x] Add SMTP delivery adapter and deployment configuration inputs without committing provider secrets.
- [x] Add email verification, password recovery, email change and global session revocation.
- [x] Add Google OIDC authorization-code flow with state, nonce, PKCE, signature/issuer/audience/expiry and verified-email checks; do not auto-provision tenant access.
- [x] Add learner/staff sign-in entry points, invitation acceptance and account-security pages.
- [x] Add a distinct funder membership role for the M174 institutional lifecycle.
- [x] Add invitation, Google OIDC, email-change, recovery, funder-role and course-enrolment tests.
- [x] Verify migration upgrade/downgrade/re-upgrade against a disposable PostgreSQL 17/PostGIS 3.5 integration database.
- [x] Full backend suite: 326 passed, 4 skipped; 15 upstream deprecation warnings only.
- [ ] Configure SMTP and Google OAuth secrets and complete real-mail/real-Google staging acceptance.
- [ ] Complete programme-scoped staff/researcher/partner policy enforcement before advertising those scopes.

## M175 — Research and climate intelligence

- [ ] Complete provider-backed research discovery, governance, ingestion, quality review and reproducible analysis workflows.
- [ ] Complete regional climate products with explicit units, coverage, baselines, uncertainty, missingness, licensing and provenance.
- [ ] Publish evidence-backed reports and keep synthetic staging fixtures separate from observed data and funder outcomes.

## M174 — Verified partner and funder operations

- [x] Explicit partner-to-membership access grants with revocation and audit events.
- [x] Partner/funder invitations bound to verified, active partner records and consented contacts.
- [x] Programme listings and partner reports filtered to the linked partner record.
- [x] Funder-only award, budget-line and ledger reporting; currency-safe totals and deliverable visibility.
- [x] Due-diligence review lifecycle with failed/overdue checks blocking external portal access.
- [x] Agreement draft/review/approval/signature/activation/closeout state machine.
- [x] Partner/funder portal and administration workflows.
- [x] Partner-authorised programme and funder portfolio CSV exports with formula-injection protection and private/no-store responses.
- [x] PostgreSQL/PostGIS migration validation through revision 0073_partner_governance.
- [x] Focused partner/funder integration tests pass, including remediation and renewed screening.
- [x] Ruff and MyPy pass; frontend typecheck and ESLint pass.
- [x] Production frontend build, including static page generation and standalone tracing.
- [x] Required GitHub CI matrix passes on the final PR head (Python 3.11/3.12/3.13, geospatial, operations scripts and web).
- [x] PR #177 merged to main as \`b34cd850d6f30aa49482eb4febe2f5c29c86e717\`.
- [x] Deploy both Render services to staging commit `2c516d3c46cfb5793be122e4e6a65d91179afdcc`; both Render services report live.
- [ ] Complete authenticated staging acceptance with actual partner/funder accounts.

**Status: implementation and focused tests complete; required CI passed, PR #177 is merged, and both Render services are live on staging commit `2c516d3`. Authenticated partner/funder acceptance with real accounts remains.** See docs/operations/partner-and-funder-management.md.


## M175 — Durable research and climate provider operations (in progress)

- [x] Add durable queued climate ingestion records with validated request payloads and persisted retry metadata.
- [x] Add tenant-scoped queue submission and individual job status APIs behind a disabled-by-default feature flag.
- [x] Add a separate database-polled worker with SKIP LOCKED claiming, 20-minute leases, abandoned-job recovery and bounded retries.
- [x] Preserve atomic observation persistence and the existing independent quality-review/publication gates.
- [x] Add Climate Studio polling for queued/running jobs and attempt visibility.
- [x] Add operational documentation and a separate Render worker deployment procedure.
- [x] Deploy API and web services to staging commit `2c516d3`; PostgreSQL migrations 0072–0074 applied and API health checks returned HTTP 200.
- [ ] Keep queue mode disabled until a separately provisioned and approved worker is deployed; complete a real provider-job acceptance before enabling it.
- [x] Verify migration 0074 upgrade/downgrade/re-upgrade on PostgreSQL/PostGIS.
- [x] Focused worker, queue API, existing climate ingestion and persistence tests pass (41 tests including the public-release schema regression).
- [x] Complete worker, queue API, existing climate ingestion, persistence and public-release schema regression tests (41 passed).
- [x] Ruff, MyPy, frontend typecheck, ESLint, frontend unit tests (22 passed) and Next.js production build.
- [x] Final full backend regression CI passed on the merged PR head after adding server-side defaults for queue attempt columns.
- [x] GitHub Actions CI run `46193346988` passed all six jobs: Python 3.11/3.12/3.13, geospatial, operations scripts/API container and web/container.
- [ ] Confirm Render workspace and approve a billable Background Worker before enabling queue mode.
- [ ] Run authenticated staging acceptance with a real provider job, retry/recovery path, independent review and public release workflow.
- [x] Configure staging Copernicus CDS URL/token, install runtime dependencies and accept the ERA5 single-levels dataset terms.
- [x] Retrieve a bounded one-hour/one-cell ERA5 NetCDF sample and decode its `t2m` field into a normalized platform measurement.
- [x] Fix CDS NetCDF short-name mapping (`t2m`/`tp`), explicit netCDF4 backend opening and scalar point extraction; add adapter regression coverage.
- [x] Full backend suite after the adapter changes: 338 passed, 4 skipped; Ruff and MyPy passed.
- [ ] Exercise authenticated organization API ingestion, independent quality review and the governed public-release workflow using the live provider.

## M176 — Learner personal participation dashboard

- [x] Extend the authenticated learner dashboard to retrieve the signed-in learner's own attendance and mentorship records through the tenant-scoped personal-history APIs.
- [x] Present mentorship relationship/status and recent attendance with course/session context and explicit empty states.
- [x] Keep learner identity derived from the access token; no learner ID is accepted from the browser for personal-history reads.
- [x] Do not render staff mentorship notes in the learner UI; intervention notes remain staff-only.
- [x] Restore the classroom action for `in_progress` enrolments so learners can resume an already-started course.
- [x] Keep public course discovery and unauthenticated learner views unchanged.
- [x] Add responsive two-column history layout with a single-column mobile presentation.
- [x] `git diff --check`, frontend typecheck, ESLint (0 errors; existing image-optimisation warnings), and frontend unit tests pass (22 tests).
- [x] Complete optimized production build, GitHub CI (run `46251102709`, all six jobs passed) and staging deployment verification; API and web services are live on `ad05e5c295badd0153f5b8093eba3c4ffe57f3de`.
- [ ] Complete authenticated browser acceptance for learner-only account, owner dual-role account and staff-only account.


## M177 — Reliable staff learning operations forms

**Status: implemented, CI-validated and deployed to staging on 29 November 2026.**

- [x] Capture form elements synchronously before awaiting network requests in module, lesson, assessment, attendance, bulk-attendance, mentorship and evaluation handlers.
- [x] Reset forms only after the mutation succeeds; preserve entered values on mutation failures and distinguish refresh errors from save failures to prevent duplicate submissions.
- [x] Keep the existing API authorization and published-versus-draft content boundary unchanged.
- [x] Frontend typecheck, ESLint (zero errors; five existing image-optimisation warnings) and unit tests (22 passed).
- [x] GitHub Actions run `46252550814` passes all six jobs, including frontend production/container build and Python 3.11/3.12/3.13 quality suites.
- [x] Both Render API and web services are live on commit `d2ef3f21ae0e42fcef7c843d23195e15dab711cc`.
- [x] Public route smoke checks pass for `/workspace/learning-admin`, `/workspace/learning-admin/interventions`, `/learners`, `/learners/sign-in` and `/workspace/research/climate`; API health returns HTTP 200.
- [ ] Authenticated staff browser acceptance for module/lesson authoring, assessment evaluation, attendance and mentorship operations.

Public route checks verify routing and service availability only; they do not replace role-scoped authenticated acceptance.

## M178 — Learner classroom mutation and refresh reliability

- [x] Separate successful lesson completion, quiz attempts and written assessment submissions from subsequent progress-refresh failures.
- [x] Preserve success feedback and quiz results when the progress read fails; show an explicit refresh warning instead of reporting a successful write as a failed submission.
- [x] Clear written-assessment input only after the submission endpoint confirms success.
- [x] Frontend TypeScript typecheck passed; ESLint passed with five pre-existing image-optimisation warnings; frontend tests 22/22 passed.
- [x] GitHub Actions run `46260573233` passed all six jobs, including frontend production/container build and Python 3.11/3.12/3.13 quality suites.
- [x] Both Render API and web services are live on commit `224212fdd8ed1de813f2daa12eb64f9ae00aaa79`.
- [ ] Authenticated learner browser acceptance for lesson completion, quiz attempts, written assessments and certificate access.

**Status: implementation, local checks, CI and staging deployment complete; authenticated learner acceptance remains.**

## M179 — Learner enrolment workflow reliability

- [x] Preserve successful course-application confirmation when the subsequent learner-dashboard refresh fails.
- [x] Distinguish application-write failures from dashboard-read failures and instruct the learner to reload for the latest status.
- [x] Keep application authorization, approval and enrolment policy unchanged.
- [x] Frontend TypeScript typecheck passed; ESLint passed with five pre-existing image-optimisation warnings; frontend tests 24/24 passed; `git diff --check` passed.
- [x] Add focused regression tests proving successful application writes remain successful when dashboard refresh fails, and failed writes do not trigger refresh or success feedback.
- [x] Backend integration suite exercises public application, staff approval, cohort assignment, learner classroom progress, assessment and certificate issuance/verification/revocation.
- [x] GitHub Actions run `46262255811` passed all six jobs (Python 3.11/3.12/3.13, geospatial, operations scripts and web).
- [x] Both Render API and web services are live on commit `c13fae68325e2ac511591adbac738e9243ca4801`.
- [ ] Authenticated learner browser acceptance for application, approval, classroom access, progress and certificate.

## M180 — Published curriculum structural integrity

- [x] Block module creation after course publication.
- [x] Block lesson creation after course publication, including through a module belonging to a published course.
- [x] Block course, module and lesson metadata edits after publication; preserve draft authoring.
- [x] Add regression assertions proving published-course structural mutations return HTTP 409.
- [x] Focused learning API tests: 2 passed; Ruff and `git diff --check` passed.
- [x] GitHub Actions run `46262635190` passed all six jobs.
- [x] Both Render API and web services are live on commit `a46f2ee4843cf259d33ccc9d355da693bf134a69`.
- [ ] Authenticated staff browser acceptance of draft authoring, publish, and rejected post-publication structural edits.
- [ ] Introduce reviewed curriculum revisions before enabling controlled updates to published material. Assessment and resource creation currently remain separate append workflows and are not covered by this structural freeze.

**Status: implementation, focused tests, CI and staging deployment complete; authenticated staff acceptance and versioned revision workflow remain.**

## M181 — Versioned curriculum revision workflow

- [x] Add the revision persistence model and Alembic migration, including revision lineage, lifecycle status, immutable JSON snapshot, reviewer/publisher attribution and timestamps.
- [x] Capture a deterministic publication snapshot of course metadata, ordered modules/lessons, assessment definitions and linked resource metadata.
- [x] Bind new learner applications to the current published revision and backfill revision 1 for existing published courses, pinning all pre-existing enrolments during migration.
- [x] Add a tenant-scoped, management-role-protected revision history endpoint and regression coverage for snapshot content and enrolment pinning.
- [x] Add editable draft revisions copied from the current published snapshot, with explicit submit-for-review, approval, publication and supersession transitions.
- [x] Record revision creation, submission, review and publication in the organisation audit stream.
- [x] Switch public curriculum and learner curriculum, assessment catalogue, quiz display/scoring and resource reads to the appropriate published or enrolment-pinned revision.
- [x] Require a draft revision before adding or editing modules, lessons, assessments and resources on a published course; append/update definitions in the draft snapshot while preserving earlier enrolments.
- [x] Use enrolment-pinned assessment definitions for learner progress, quiz scoring and cohort risk-review overdue signals.
- [x] Validate that snapshot module, lesson, assessment and resource identifiers belong to the course before review/publication.
- [x] Validate upgrade, downgrade and re-upgrade of revisions 0075/0076 against an isolated PostgreSQL 17/PostGIS database, including existing published-course data and enrolment backfill.
- [x] Add the learning-admin revision panel for draft creation, history, submit, approve/request changes and publish; enable curriculum editing only while a draft revision is active.
- [x] Run the complete backend suite locally: 338 passed, 4 skipped; run frontend typecheck and 24 frontend tests.
- [x] Complete GitHub CI across Python 3.11/3.12/3.13, web, geospatial and operations jobs; deploy API and web to staging and verify migrations 0075/0076.
- [ ] Complete authenticated staff/learner browser acceptance and accessibility review.

**Status: revision lifecycle, migration backfill, pinned learner operations and staff UI are deployed to staging in `ac864f5`; 338 backend tests, 24 frontend tests, typecheck, lint, PostgreSQL migration round-trip and all six CI jobs passed. Authenticated browser acceptance remains pending.**


## M182 — Platform tutorial and presentation workflow

- [x] Publish a role-aware tutorial covering public visitors, learners, learning staff, researchers, climate operators/reviewers and organisation administrators.
- [x] Document portal entry points, sign-in/role boundaries, learner journeys, course authoring, enrolment, research governance, climate release controls and troubleshooting.
- [x] Publish repeatable 7-, 12- and 20-minute presentation paths with named operating roles and preparation/rehearsal checklists.
- [x] Add evidence/claims guardrails for synthetic climate fixtures, demo learners, imported publications, partner prospects, pilot curriculum and unaccepted integrations.
- [x] Add audience Q&A, fallback protocol, follow-up workflow and a decision/action log template.
- [x] Add in-product learning operations guide and presentation workspace entry points.
- [ ] Complete authenticated browser acceptance, accessibility review and live navigation/link validation.

**Status: documentation and in-product entry points pushed in `b255dac`; CI and both Render deployments succeeded. Public route smoke checks passed; authenticated browser acceptance and accessibility review remain pending.**


## M183 — Learner-facing curriculum version transparency

- [x] Expose the enrolled revision number in the authenticated learner progress response, resolved from the learner's own pinned enrolment revision.
- [x] Display the pinned curriculum revision in the classroom and explain that newer publications do not silently change the learner's course version.
- [x] Add regression coverage proving an existing learner remains on revision 1 after revision 2 is published.
- [x] Add revision number to learner dashboard enrolment cards, learner application summaries and authorised staff enrolment records.
- [x] Backend learning API tests: 2 passed; Ruff, MyPy and formatting checks passed.
- [x] Frontend typecheck, targeted ESLint and frontend unit tests: 24 passed.
- [x] Complete GitHub CI run 46292241616 across Python 3.11/3.12/3.13, web, geospatial and operations jobs.
- [x] Deploy API and web services; public learner, staff guide and learning-admin route smoke checks returned HTTP 200; protected learner progress returned HTTP 401 without a session.
- [ ] Complete authenticated staff/learner browser acceptance and accessibility review.

**Status: learner and staff revision transparency deployed on c851e65; CI is green and public route smoke checks pass. Authenticated role-specific acceptance remains pending.**


## M184 — Cohort risk-review export

- [x] Add a management-role-protected, tenant-scoped CSV export for cohort advisory risk reviews.
- [x] Include cohort summary, configured thresholds, pseudonymous learner references and the three evidence-state dimensions (activity, attendance and assessments).
- [x] Exclude direct learner identifiers, staff intervention notes and resolution details from the export.
- [x] Escape spreadsheet formula-leading cell values to reduce CSV formula-injection risk.
- [x] Add an authenticated web-client download helper that preserves the same-origin HttpOnly session and surfaces API errors.
- [x] Add an Export CSV action to the learner-support workspace.
- [x] Add regression coverage for CSV response, pseudonymous references, omitted private notes and learner-role denial.
- [x] Backend learning API tests: 2 passed; Ruff, MyPy and diff checks passed.
- [x] Frontend typecheck, targeted ESLint and 24 frontend tests passed.
- [ ] Complete GitHub CI, staging deployment and authenticated browser acceptance.

**Status: implementation and local validation complete; CI and staging deployment pending. Export is an advisory operational report, not a learner eligibility or grading decision.**
