# NextGen For Earth — Product Status, Priorities and Acceptance Roadmap

**Working baseline:** `feat/admin-workspace-ui-polish-m116`
**Roadmap branch:** `feat/admin-workspace-ui-polish-m116`
**Review date:** 29 November 2026

This document is the product-facing source of truth for what the repository currently implements, what is only seeded or demonstrated, and what remains to be accepted. A checked item means the implementation and its acceptance evidence have been verified; code presence or a successful build alone is not sufficient.

## Product proposition

NextGen For Earth is being developed as the organisation's digital operating platform: a public experience connected to governed internal workflows for people, programmes, learning, research, climate intelligence, partners and evidence of impact.

The public website communicates the mission. The authenticated workspace operates the organisation. Public claims must remain traceable to approved source records and evidence.

## Verified repository baseline

The feature branch already contains substantial backend and portal foundations:

- Organisation-scoped identity, memberships, role governance, invitations, ownership controls and audit history.
- Programmes, projects, activities, deliverables, goals, milestones, assignments, participation and volunteer workflows.
- Research study and dataset registries, proposals, versioned protocols, ethics review, collaborators, publications, dataset review, file versioning, quarantine/scanning, download grants, export manifests and analysis-run provenance.
- OpenAlex lookup/import and publication metadata refresh with provenance.
- Climate provider contracts and ingestion adapters for NASA POWER and CHIRPS v3; a Copernicus ERA5 adapter exists behind optional runtime dependencies and CDS configuration.
- Climate quality review, spatial/time filtering, descriptive statistics, screening/coverage reports and anomaly workflows.
- ODK Central connection configuration, form discovery/mapping, paginated OData sync, idempotency and sync history; live Central acceptance still requires a separately configured test Central account and worker.
- Learning course/module/lesson authoring, enrolment, assessments, progress, mentorship, attendance and certificate workflows; learner self-service now includes personal attendance and mentorship history, with active-course resume support.
- Public CMS, partner registry, people directory and role-specific portal foundations.
- FastAPI, PostgreSQL/PostGIS, Next.js, Docker and Render deployment architecture.

Repository documentation and tests establish implementation intent and local/CI coverage. They do not establish that every workflow is currently configured, populated or accepted on the live staging deployment.

## M172 — Learner portal and staging demonstration journeys (merged and deployed)

M172 merged through [PR #176](https://github.com/safuh/Stagingnextgenearth/pull/176) at `0ebc2f8fe67b65b2bab17a97e8cd62292ad271ea` and is live on both staging Render services. The dedicated `/learners/sign-in` route, invitation-only staff registration notice and staging learner demo seed are deployed. API health and public registration denial were verified; startup logs confirmed owner learner access and four synthetic completed learner journeys. Final authenticated owner login and staff roster/report inspection remain manual acceptance items. Synthetic learners are not real participants or impact evidence.

## M173 — Identity and account lifecycle

The `feat/identity-lifecycle-m173` implementation adds one-time hashed tokens; SMTP delivery boundary; new/existing account invitation acceptance; resend/rotation and revocation; email verification and email changes; password recovery; global session revocation; Google OIDC with state, nonce, PKCE and verified-email checks; separate learner/staff Google sign-in; account security UI; and a distinct funder membership role. Learner invitations can be scoped to a published course and matching cohort, creating an approved enrolment. Staff/researcher programme scopes are deliberately rejected until the relevant API policy enforcement is complete.

The full backend suite passed locally (326 passed, 4 skipped); Ruff and mypy passed; frontend typecheck, 22 tests, lint and production Next.js build passed. The PostgreSQL 17/PostGIS 3.5 migration upgrade/downgrade/re-upgrade test also passed. The disposable PostgreSQL 17/PostGIS 3.5 migration integration test passed locally (upgrade, schema assertions, downgrade and re-upgrade). Production email delivery and Google sign-in still require provider credentials and live acceptance. Production email delivery and Google sign-in are not active until SMTP and Google OAuth secrets are configured in Render and validated against controlled accounts. See [IDENTITY_OPERATIONS.md](IDENTITY_OPERATIONS.md) for deployment and acceptance instructions.

## Important distinction: seeded versus production-quality content

The idempotent staging demo seed creates four published pilot courses: Research Methods and Evidence Practice, Climate and Health Resilience, Youth Climate Stewardship and Community Action, and Indigenous and Community Knowledge for Climate Resilience. The pilot contains 28 ordered modules and 86 substantive lessons with further-reading links, four formative quizzes and learner progress support. Four private, staff-editable authoring drafts mirror the published tracks without changing learner-facing content. It is a subject-matter review pilot, not accredited training or a final approved curriculum.

The seed also imports website-listed people, partners, programmes, publications and impact claims. These are source-attributed records, not proof of current employment, signed partner agreements, audited impact or scientific validation. Review and correct these records with organisational owners before using them as authoritative evidence.

## Priority 1 — Research intelligence workflow

### Product outcome

A researcher or administrator can move a research record from discovery or creation through planning, governance, data acquisition, analysis, publication and evidence-backed reporting. A leadership user can understand the status and evidence without confusing imported metadata with approved research.

### Required user journey

1. **Research library:** browse imported website publications and organisation research records. Distinguish publication, study, proposal, dataset, field observation and external literature.
2. **Import and enrich:** search OpenAlex by DOI, title, author, ORCID or institution; preview candidates; explicitly select fields to import; retain provider ID, retrieval time, source URL and original metadata snapshot.
3. **Create research:** create a new study with title, plain-language summary, research question, objectives, theme, geography, lead researcher, collaborators, intended outputs and proposed dates. Save as concept/draft.
4. **Plan:** create proposal versions, milestones, tasks, protocol versions, methods, sampling, instruments, data-management plan, risk and safeguarding notes.
5. **Govern:** route protocol and ethics/safeguarding decisions to independent reviewers. Record decision, reviewer, date, conditions and version. Block activation until required approvals exist.
6. **Collect/register data:** register dataset metadata and dictionary; attach source/provider/licence and collection period; upload through private storage; quarantine and scan; submit for independent review.
7. **Analyse:** create reproducible analysis runs from approved dataset versions; record parameters, software, random seed, output checksums and limitations.
8. **Publish:** link DOI/ORCID/OpenAlex metadata, select approved outputs and publish only after editorial/research governance checks.
9. **Report:** show workflow state, milestones, outputs, datasets, collaborators, quality flags, analysis lineage and evidence. Never equate record counts with research quality or impact.

### Research workspace views

- **Portfolio overview:** studies by lifecycle, theme, region, lead, risk and due date.
- **Research record:** overview, objectives, collaborators, proposal/protocol versions, ethics, milestones, datasets, publications, analysis runs and audit trail.
- **Discovery:** OpenAlex search/preview/import with explicit field selection and duplicate resolution.
- **Create study wizard:** progressive sections, save draft, validation and confirmation.
- **Review queues:** proposal, protocol, ethics and dataset decisions with separation-of-duty controls.
- **Dataset workspace:** metadata, dictionary, versions, scan state, review history and authorised download action.
- **Analysis workspace:** selected dataset/version, bounded filters, descriptive outputs, charts/maps where supported, provenance and caveats.
- **Publication workspace:** publication registry, external metadata refresh preview and selected-field import.
- **Evidence ledger:** source, actor, timestamp, record/version, approval and immutable event references.

### Research acceptance criteria

- Imported website publications remain visibly source-attributed and can be reconciled with DOI/provider metadata.
- Duplicate matching uses persistent identifiers first and a reviewable title/author/year fallback; no silent destructive merge.
- Study creation saves a concept record and binds the lead researcher to the authenticated caller.
- Protocol/ethics gates are enforced server-side; the UI cannot advance a study by hiding controls.
- Dataset upload, scan, review and download preserve quarantine and independent approval semantics.
- Analysis outputs identify the exact source dataset versions and configuration.
- All lists, charts and maps are tenant-scoped and state their time window, unit, quality filter and missing-data policy.
- A complete demo can use imported public research plus clearly labelled synthetic records without claiming live ODK data.

## Public climate intelligence — required public product surface

Climate intelligence must be available from the public website, not only the authenticated researcher portal. This is a product requirement and a separate publication surface over the same provider/evidence infrastructure.

- Public route: `/climate-intelligence`, with insight detail and methodology pages.
- Public API: anonymous, read-only, bounded endpoints for overview, published releases, time series, regional summaries, insights and public provider/source metadata.
- Real provider-backed public data is served only through an explicit `ClimatePublicRelease` publication workflow. Existing `ClimateObservation.quality_status='verified'` means quality reviewed; it does not grant permission for public disclosure. The opt-in staging fixture catalogue is a separate, prominently labelled demonstration exception.
- Real provider-backed releases must pass the independent reviewer and publisher workflow before publication. Verified observations alone do not imply publication permission.
- Staging may publish a small, deterministic synthetic fixture catalogue only when `DEPLOYMENT_STAGE=staging` and the explicit `CLIMATE_DEMO_SEED_ENABLED=true` flag are both set in the dedicated staging service. The runtime security profile may remain `ENVIRONMENT=production`. These releases use the dedicated `demo-synthetic` provider and `synthetic_demo` data class, carry prominent non-observation notices and are excluded from production public API responses.
- A `DEPLOYMENT_STAGE=production` deployment always skips synthetic climate fixtures and production APIs exclude the synthetic provider even if staging data is accidentally copied.
- Release records preserve provider/product/version, data class, unit, geography, period, baseline, method, coverage, missing-data policy, uncertainty, licence, citation, retrieval time and source lineage.
- Homepage navigation and feature card link to the public climate hub. No "live" wording unless provider latency has been measured and disclosed.

The model, anonymous read API, authenticated release workflow, public catalogue, detail charts, methodology surface, source register and research-linked insight route are implemented. The staging demo seed publishes two labelled synthetic releases and a linked field note so the complete experience can be demonstrated before provider credentials and independent review are available. Real provider-backed publication remains a separate acceptance gate.

## Priority 2 — Curriculum and learning content

### Product outcome

The platform ships four coherent, editable, organisation-owned curriculum templates aligned to the published programme pillars. Each course has measurable outcomes, modules, lesson plans, activities, assessment rubrics, safeguarding notes and certificate criteria. Templates remain drafts until organisational review.

### Initial curriculum catalogue

1. Research Methods and Evidence Practice — early-career researchers.
2. Climate and Health Resilience — healthcare workers.
3. Youth Climate Stewardship and Community Action — youth participants.
4. Indigenous and Community Knowledge for Climate Resilience — community facilitators and knowledge partners.

The detailed curriculum blueprint is in [NEXTGEN_CURRICULUM_BLUEPRINT.md](learning/NEXTGEN_CURRICULUM_BLUEPRINT.md).

### Learning acceptance criteria

- Each course has an audience, prerequisites, workload, delivery mode, measurable outcomes and completion rules.
- Modules contain substantive lesson plans rather than placeholder text.
- Lessons include learning objectives, facilitator guidance, learner activity, resources, reflection and evidence of completion.
- Assessments map to course outcomes and use transparent rubrics; objective quizzes are scored server-side.
- Learner access requires approved enrolment; staff review permissions remain API-enforced.
- Attendance, mentorship, progress and assessment outcomes are attributable to a course cohort.
- Certificates are issued only after explicit completion criteria and are verifiable/revocable.
- Minors' safeguarding, consent and retention requirements are reviewed before live enrolment.

### Latest learner portal increment — M176 (29 November 2026)

- Authenticated learners can view their own mentorship relationship/status and recent attendance history, with course/session context and explicit empty states.
- Personal-history reads derive the learner from the authenticated session; the learner interface does not display staff-only mentorship notes.
- Learners can reopen courses with `in_progress` enrolments.
- Both Render services are live on `ad05e5c295badd0153f5b8093eba3c4ffe57f3de`; GitHub CI run `46251102709` passed all six jobs, including the optimized production build. Local frontend typecheck, lint (zero errors; five existing image-optimisation warnings) and 22 unit tests passed for the prior M176 commit. Authenticated role-specific browser acceptance remains open.

## Priority 3 — Founder and administration workspace

Complete a single operational cockpit for organisation profile, people/roles, invitations, governance, partner verification, CMS approvals, programmes, funding records, research and learning oversight. Add actionable queues, audit context, safe exports and clear data freshness.

Acceptance requires owner-controlled elevated roles, independent approval, no client-side authorization assumptions, and a demonstrable audit trail for privileged changes.

## Priority 4 — Programme operations

Complete the programme lifecycle from planning to delivery: programme owner, geography, target cohort, activities, schedules, assignments, outputs, milestones, indicator definitions, evidence and close-out. Link participation and learning records without exposing sensitive participant data.

## Priority 5 — Assessments and progress

Complete learner and staff views for outcomes, assessment attempts, feedback, attendance, mentorship and cohort progression. Preserve immutable attempt history and make completion rules explicit.

## Priority 6 — Certificates

Complete PDF issuance, unique verification code/QR, public minimal verification response, revocation, reissue policy and audit history. A certificate must not reveal private learner information.

## Priority 7 — Leadership impact

Build a leadership dashboard that separates:
- Inputs and resources.
- Activities and reach.
- Outputs and deliverables.
- Outcomes and changes.
- Longer-term impact.

Every metric must carry definition, unit, reporting period, geography, source, verification state, owner and last-updated timestamp. Website-reported figures must be labelled as such until evidence is reviewed. Never sum incompatible indicators or infer causation from activity counts.

## Priority 8 — Partner and funder reporting

Create partner-specific programme views, grant/opportunity records, budgets, commitments, deliverables, indicator snapshots, evidence attachments and exportable reports. Apply minimum-cohort suppression and strict tenant/partner access. Do not add payment processing without a separately approved scope.

## Priority 9 — Production hardening (continuous)

- Browser end-to-end tests for founder, researcher, learner, programme manager and partner journeys.
- Security and privacy review, safeguarding review and threat modelling.
- Edge/API rate limits, abuse protection, CSRF/session review and dependency scanning.
- Staging/production separation, secret rotation, least privilege and audit-log retention.
- Database backup automation, off-site retention and tested restore drills; object storage recovery plan.
- Health/readiness checks, structured logs, metrics, alerts and incident runbooks.
- Explicit migration/release process, rollback plan and immutable deployed commit record.
- Load testing for provider ingestion and background workers.
- Accessibility, responsive/mobile QA and reduced-motion checks.

## Climate intelligence provider strategy

The platform must not rely only on user-submitted observations. Build a provider registry and scheduled, bounded ingestion workflows with source attribution and quality review.

| Provider/source | Best use | Status in current repository | Next action |
|---|---|---|---|
| NASA POWER | Daily meteorological and solar point series | Adapter implemented for selected parameters | Validate operational quotas, coverage and provenance in staging |
| CHIRPS v3 | Satellite/gauge precipitation grids and area extraction | Adapter implemented | Validate variant, spatial extraction, licence and time semantics |
| Copernicus ERA5 | Reanalysis fields and derived climate indicators | Runtime dependencies and CDS credentials deployed; ERA5 licence accepted; bounded live NetCDF retrieval and adapter decoding verified on staging operator environment | Complete authenticated staging ingestion, independent quality review and governed public release |
| World Bank Climate Change Knowledge Portal | Country/subnational historical context and CMIP6 projections | Not integrated | Add curated indicator/period/scenario adapter with explicit model and ensemble metadata |
| ICPAC | East Africa regional climate outlooks, drought and early-warning products | Not integrated | Establish data access, licensing and update contract with provider |
| NASA GPM IMERG | Satellite precipitation and event-scale rainfall context | Not integrated | Evaluate use for rainfall event validation and temporal complement to CHIRPS |
| ODK Central | Organisation field observations and survey submissions | Connector and sync workflow implemented; live Central endpoint not available for acceptance | Use simulator for deterministic demo; require a separate test Central project for live acceptance |

Provider ingestion should run asynchronously for large jobs. The current climate ingestion endpoint is a bounded synchronous MVP; do not use it for large backfills. Add durable jobs with retries, cancellation, per-tenant quotas, idempotency, run status and alerting.

Climate dashboard outputs must expose provider, dataset/version, units, spatial resolution, temporal resolution, requested and actual coverage, transformations, missingness, quality status, licence/citation and limitations. Never interpolate or impute silently. Keep pending field observations visibly provisional and require independent review before treating them as verified.

## Public climate intelligence implementation status

The current climate implementation branch adds:
- Public climate catalogue, source register, release detail and methodology pages with an editorial high-contrast visual system.
- Authenticated Climate Studio at `/workspace/research/climate`, linked from the research workspace.
- Bounded CHIRPS v3 area ingestion form and organisation-scoped ingestion ledger.
- Per-run pending/verified/rejected counts and sample inspection.
- Audited batch quality review, with submitter self-review blocked.
- Release authoring from completed runs only when every inserted observation has an independent reviewer identity, a verified quality state and a recorded licence.
- Versioned release workflow with independent approval, publication, supersession and retraction.

The CHIRPS UI currently uses the SAT product variant and limits each request to 31 days. The release aggregation is an arithmetic mean of independently verified grid-cell observations at each timestamp; it does not impute missing values. Coverage and missingness remain unreported. NASA POWER is point-based and is not eligible for this area-aggregated public release flow.

Still required before a climate public-data demo:
- A successful live provider run in the target staging deployment.
- Independent quality review by an eligible second user.
- A published release verified through the anonymous public API and browser.
- Operational review of synchronous ingestion limits, timeouts, provider freshness and retry behaviour.

## Presentation and demo policy

Maintain these repository artefacts together:
- This status/roadmap.
- [Founder demonstration runbook](FOUNDER_DEMONSTRATION.md).
- [Founder presentation](FOUNDER_PRESENTATION.md).
- [Short demo pitch](pitch/DEMO_PITCH.md).
- [LLM development instructions](LLM_DEVELOPMENT_GUIDE.md).
- [Curriculum blueprint](learning/NEXTGEN_CURRICULUM_BLUEPRINT.md).

A demo may combine live platform records, imported website records and synthetic fixtures only when each category is labelled. Never present an unavailable provider as live, a simulated ODK endpoint as ODK Central, a website claim as independently audited impact, or an unfinished workflow as production-ready.


## Research-linked public climate insights — implementation increment

The public climate hub now has a governed editorial layer for research-linked interpretation:
- CMS supports a dedicated `climate_insight` content type and captures the linked public climate release slug and published research publication slug.
- Anonymous `/public/organizations/{slug}/climate/insights` returns only published editorial records whose linked release is currently published and whose linked publication is separately published.
- The public hub presents the insight, region/indicator context, evidence note, climate release link and research citation.
- Retracting the linked release removes the insight from the public endpoint.
- Missing links, unpublished records and internal CMS metadata are excluded.

This is a code milestone, not evidence that any editorial insight has been authored or approved in staging. The section intentionally renders a no-insights state until the complete evidence and publication chain exists.


## Learning curriculum pilot content — implementation increment

- Four published pilot tracks now have 86 substantive lessons across 28 modules. Four private authoring drafts are created once for staff curriculum work.
- Lesson content includes learning outcomes, explanatory material, applied practice and self-checks.
- Four automated formative quizzes are seeded (four questions per course; 70% pass mark).
- Lesson source links point to official WHO, IPCC, UNICEF, FAO, UNESCO and UN materials.
- Learner classroom includes course overview, module completion and improved lesson-reading layout.
- Seed script bootstraps published pilot courses only when absent, creates one private authoring draft per track when absent, and preserves all existing staff-authored published and draft content on reruns.

The content is a pilot for organisational review, not accreditation or a substitute for clinical, ethics, safeguarding or community approval. The Render API container startup runs the idempotent seed for the default demo organisation `next-gen-for-earth-demo`; other organisation slugs require an explicit seed command.


## M121 — substantive learning curriculum pilot: deployed

- Merged to staging on 26 November 2026: commit `f0b31989365fb5859fabfc28a1b10b3c95b5f517`.
- Four published pilot tracks, 28 modules, 86 lessons and four formative quizzes are included in the versioned seed catalogue, alongside four private authoring drafts.
- All six CI jobs passed on the merged commit.
- Render reports the web and API deployments live. API health checks and public course/climate catalogue requests have returned HTTP 200.
- Staging: https://nextgen-web-upag.onrender.com
- API health: https://nextgen-api-au53.onrender.com/api/health

**Acceptance boundary:** deployment and API availability are verified. Manual browser-based visual, accessibility, responsive and authenticated learner-flow acceptance remains outstanding. Curriculum remains a pilot pending relevant subject-matter review; it is not an accredited qualification.


## M122 — research portfolio source library

The authenticated research workspace includes a distinct public website publication library. It reads only published CMS publication entries for the selected organisation, separates website listings from organisation-owned studies, exposes source/DOI links and links to the existing concept-study registration form. The code is present on the staging branch; authenticated browser acceptance remains outstanding.

## M137 — publication metadata and discovery filters

The idempotent demo seed now enriches the 12 source-attributed website publication records with the authors and journal strings already present in the public catalogue and DOI names. Seed catalogue years are explicitly marked for DOI verification; editorial topic tags are explicitly marked as classifications, not source-reported keywords. The public API continues to expose only published CMS entries and its metadata allow-list. Seed years are labelled as requiring DOI verification; editorial topic tags are identified as demo-seed classifications, not source-reported keywords. The authenticated research workspace searches title, summary, author, journal, DOI, year and editorial topic, and provides year/editorial-topic filters. These are imported website references—not claims of organisational authorship, peer-review verification or linkage to a registered study.

The migration-free seed update refreshes existing demo rows as well as creating missing rows. Verify the exact organisation seed target, public catalogue count and researcher browser journey after deployment; do not mark this milestone live until CI, Render deployment and authenticated visual acceptance are complete.


## Learner risk review and facilitator interventions — implementation in progress

The next learning-management increment adds configurable cohort thresholds for inactivity, repeated absences and assessment overdue grace; deterministic evidence-based flags; explicit insufficient-data states; cohort and programme roll-ups; and staff-only follow-up records with owners, due dates, notes, resolution and cancellation. All changes are tenant-scoped and audit-recorded. Intervention notes are not learner-visible and must not contain sensitive health, disability or safeguarding information. No risk signal automatically changes a learner's enrolment, grade, eligibility or certificate status.

Local integration coverage now exercises the no-data state, current activity, repeated absences, overdue assessment, owner validation, follow-up lifecycle, terminal-state enforcement and tenant isolation. The dedicated workspace is implemented locally. Migration verification, full CI and authenticated staging acceptance are the remaining release gates; this capability is not yet live. See [the learner risk and intervention operating guide](learning/LEARNER_RISK_AND_INTERVENTIONS.md).


## Latest delivery update — M170 and M171

- M170 learner risk review and facilitator interventions are merged and deployed on staging commit `407c3a6795d06b3041ac6f153391aefb047193cb`. Both Render services are live on that SHA; migration `0068_learning_interventions` is applied. Public curriculum has four pathways, 28 modules and 86 lessons. Authenticated facilitator acceptance remains open.
- M171 self-service organisation onboarding is merged and deployed as `ef67959a7b3f12cb26bbefd413f02fd0348feaa8`. It adds `/workspace/organisations/new`, first-run setup, organisation-context selection and atomic `organization.created` audit history. Migration `0069_organization_creation_audit` is applied on staging.
- M171 checks: all six CI jobs passed; local focused organisation creation/duplicate-slug/audit and whitespace-name tests passed; Ruff, mypy, frontend typecheck/lint, 22 frontend unit tests and production build passed. API and web are live on the merge SHA; route smoke tests passed. Authenticated browser acceptance remains open.
- Remaining operational acceptance includes authenticated tenant creation, invitations, researcher study creation, cross-tenant isolation, curriculum draft governance, learner outcome tracking and provider-backed climate release review.

## Next delivery milestones

- **M173 — Identity and secure onboarding:** implementation branch `feat/identity-lifecycle-m173`; provider configuration and live acceptance remain open. See [IDENTITY_OPERATIONS.md](IDENTITY_OPERATIONS.md).
- **M174 — Partner and funder lifecycle:** implementation, six-job CI and staging deployment are complete on staging commit `2c516d3`; authenticated partner/funder acceptance with real accounts remains.
- **M175 — Research integrations and climate intelligence:** continue provider-backed discovery, governed ingestion, reproducibility, regional products and evidence-linked public reporting.

## M174 — Partner and funder lifecycle

The merged M174 implementation binds each external partner/funder membership to an explicitly verified partner record, requires a named consented contact for invitations, scopes programme listings and partner reports to linked programmes, and provides funder-only award/ledger/budget/deliverable reporting. It also adds due-diligence reviews and a signed-agreement state machine. Revisions 0072 and 0073 passed disposable PostgreSQL/PostGIS migration acceptance. Required GitHub CI passed across all six jobs and PR #177 was merged to main as b34cd85. Render deployment and authenticated partner/funder staging acceptance remain pending workspace confirmation.

Operational boundaries: private document references are metadata only; secure document upload, retention and malware scanning must be configured before real signed agreements or due-diligence evidence are uploaded. Funding commitments are not disbursements, and reporting totals remain separated by award currency.


## M175 — Research and climate intelligence operations

M175 has started with durable provider ingestion. The API can persist bounded
provider requests as queued jobs, and a separate worker claims them using
PostgreSQL row locking, expiring leases and bounded retry backoff. The queue is
disabled by default; the existing synchronous endpoint remains the safe
fallback until a dedicated Render Background Worker is provisioned and
accepted. Migration 0074 has passed PostgreSQL/PostGIS upgrade, downgrade and
re-upgrade. Focused worker/API/provider persistence and public-release regression tests pass
(41 tests); Ruff, MyPy, frontend typecheck/lint/unit tests and the Next.js
production build pass. The first full backend run had 334 passes and four skips,
with one raw-SQL fixture default failure; the affected test passed after
adding server-side model defaults. The final GitHub Actions matrix passed all
six jobs on Python 3.11, 3.12 and 3.13, geospatial, operations scripts and web.
PR #178 merged to main as `b1282dc`; both Render services now run staging
commit `2c516d3`, and migration 0074 is applied. Queue mode remains disabled
until a dedicated Background Worker is separately provisioned and accepted.

Copernicus ERA5 now has its CDS URL/token configured on the staging API service,
with `cdsapi`, `xarray` and `netCDF4` in the deployed runtime. After the account
accepted the ERA5 single-levels licence, a bounded one-hour, one-cell retrieval
returned a valid NetCDF file. The application decoder was exercised against
that exact file and produced a normalized `air_temperature_2m` measurement
with its source Kelvin unit and nearest-grid coordinates. The decoder also now
maps CDS request identifiers (`2m_temperature`, `total_precipitation`) to the
NetCDF short names (`t2m`, `tp`) and opens NetCDF through the explicit
`netcdf4` backend. This proves provider retrieval and normalization in the
operator environment; it does not yet prove authenticated API persistence,
independent quality review or public release on staging.

The next research-intelligence increments will extend scholarly discovery
beyond OpenAlex (Crossref reconciliation and curated source discovery), make
provider coverage/freshness/quality and provenance visible in the climate
workspace, and connect reproducible climate analyses and reviewed evidence to
research studies and partner/funder reporting. External provider data and
synthetic demo fixtures must remain separately labelled.

## M176 — Learner personal participation dashboard

The authenticated learner home now combines enrolment status with the learner's
own mentorship relationships and attendance history, and keeps the classroom
action available for `in_progress` enrolments so learners can resume a course. It uses the existing
principal-scoped, tenant-scoped `/my-mentorships` and `/my-attendance` APIs,
shows clear empty states, limits the dashboard attendance preview to the 12
most recent records, and uses a responsive layout. The learner UI does not
render staff mentorship notes. Public course discovery is unchanged. Local
frontend typecheck, ESLint (zero errors; existing image-optimisation warnings)
and all 22 frontend unit tests pass. Optimized build, CI, staging deployment
and authenticated browser acceptance remain release gates.
