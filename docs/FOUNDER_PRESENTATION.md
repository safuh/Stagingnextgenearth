# NextGen For Earth — Founder and Partner Presentation

**From a public website to a connected organisational operating platform**  
**Status snapshot:** 28 November 2026  
**Audience:** Founder, board, programme leadership, institutional partners and funders

## 1. The opportunity

NextGen For Earth works across research capacity building, healthcare worker training, youth climate stewardship and Indigenous knowledge transfer. Its public presence communicates that mission, programmes, research activity, partnerships and impact claims. The opportunity is to connect that public story to the operational systems that coordinate delivery and preserve evidence.

## 2. The proposition

One connected platform with two complementary surfaces:

- **Public experience:** approved organisational story, programmes, research, people, partners, learning opportunities and evidence.
- **Organisation workspace:** governed records and workflows for people, roles, programmes, activities, learning, research, climate data, partnerships, content and reporting.

The objective is to establish one organisational source of truth, not to replace the organisation's mission or public identity.

## 3. What is already implemented in the repository

The staging product contains substantial platform foundations:

- FastAPI, PostgreSQL/PostGIS, Next.js, Docker and Render deployment architecture.
- Organisation membership, roles, invitations, founder/admin governance and audit history.
- People directory, partner registry, programme/project/activity and CMS foundations.
- Research study and dataset records, proposal/protocol versioning, ethics review, collaborators, publication metadata, file quarantine/scanning, dataset review and reproducible analysis provenance.
- OpenAlex publication discovery and metadata workflows.
- NASA POWER and CHIRPS v3 climate ingestion adapters; Copernicus ERA5 adapter code with optional runtime requirements and CDS configuration.
- Climate quality review, bounded spatial/time queries, descriptive statistics, coverage and anomaly workflows.
- ODK Central connector and sync workflows; live acceptance requires a separately configured test Central project.
- Learning course/module/lesson, enrolment, assessment, progress, mentorship, attendance and certificate foundations.

This is a product/repository status statement. Live staging deployments are verified, but human browser, authenticated role and provider acceptance remain separate release gates.

## 4. Research and climate intelligence — first product priority

The research workspace is being developed as an end-to-end evidence workflow:

**Discover → create study → plan → protocol and ethics review → collect/register data → quality review → analyse → publish → report.**

The demo begins with the 12 source-attributed publication listings already shown on the public website. The research workspace preserves each listing's author string, journal/venue, year and DOI, with search plus year and clearly labelled editorial-topic filters. Editorial topic tags are classifications for catalogue discovery, not source-reported keywords. These imported references remain distinct from organisation-owned study records. External scholarly metadata can enrich them through OpenAlex with explicit field selection and provenance. Researchers can create new studies and retain them as concepts until the required governance gates are met.

Climate intelligence is not limited to manually entered observations. The current architecture includes NASA POWER and CHIRPS v3 adapters, with ERA5 requiring deployment configuration. The proposed next provider layer includes World Bank climate projections, ICPAC regional products and NASA GPM precipitation. Every chart and map must identify source, unit, period, geography, coverage, quality state and limitations.

Where a live ODK Central test endpoint is unavailable, the demonstration will use the repository's synthetic simulator and label the records as synthetic. It will not be represented as a live Central integration test.

## 5. Public climate intelligence — visible mission capability

Climate intelligence will be available on the public website as a dedicated hub, alongside the deeper authenticated research workspace. The public experience will present Kenya and East Africa rainfall, temperature/heat, drought/vegetation and climate-health context where suitable source data and approved releases exist.

The public site will not query private observation records directly. Researchers prepare a versioned public release from eligible provider or reviewed organisation data; an independent reviewer approves it; an authorised publisher makes it public. Every chart and map identifies provider/product, data class, unit, geography, period, baseline, method, coverage, missingness, uncertainty, licence and limitations.

The first public climate runtime increment now includes a governed release API, versioning and audit events, a public evidence catalogue, release detail pages and methodology notes. The authenticated Climate Studio at `/workspace/research/climate` connects bounded CHIRPS v3 ingestion, provider-run history, sample inspection, batch quality review, release drafting and independent approval/publication. The public interface uses a high-contrast editorial data design; the research studio uses a dark, technical operations interface.

The staging hub is populated with two published synthetic demonstration releases: a 72-month rainfall series and a 72-month temperature series, regional comparison values, a public source register and a research-linked field note. The pages prominently disclose that these are deterministic fixtures, not measured climate conditions or scientific findings. This gives the founder demo a complete, interactive public climate experience while real provider access is being validated. The production API excludes the synthetic provider; production releases still require actual provider ingestion, independent quality review and authorised publication. NASA POWER remains point-based in the current adapter; the public area-release path uses bounded-area providers such as CHIRPS. The catalogue also exposes three distinct freshness dimensions: publication time, provider source-retrieval time and the end of the period represented by the published evidence. These values must not be conflated with live conditions. Public catalogue reads use representation-specific ETags so unchanged responses can be revalidated through the web backend-for-frontend without weakening no-store handling for private routes.

## 6. Learning and curriculum — second product priority

The demo seed now publishes four pilot tracks with 28 modules and 86 substantive lessons, further-reading links and four formative quizzes. A separate M172 local implementation adds a dedicated `/learners/sign-in` surface, an additive learner role for the canonical owner/admin, and four synthetic reporting identities that each complete a different published curriculum. The `.test` identities are non-loginable staging fixtures, not actual participants or outcome evidence. The learner portal and synthetic reporting journeys are merged and deployed to staging. The content remains a subject-matter review pilot rather than accredited or finally approved instructional material:

1. Research Methods and Evidence Practice.
2. Climate and Health Resilience.
3. Youth Climate Stewardship and Community Action.
4. Indigenous and Community Knowledge for Climate Resilience.

Each curriculum is designed around measurable outcomes, lesson plans, practical activities, assessment rubrics, safeguarding requirements and transparent certificate criteria. The Indigenous knowledge track requires community-led governance, permissions and benefit-sharing.

## 7. What remains to complete

- Finish the connected research authoring, governance, discovery and climate analysis experience.
- Obtain research, clinical, safeguarding, accessibility and community-lead review of the substantive pilot lessons and formative quizzes before cohort delivery.
- Complete founder/admin operational queues and governance visibility.
- Improve programme delivery, participant progression and cohort operations.
- Complete end-to-end learner assessment, progress and certificate acceptance; verify certificate wording does not imply accreditation.
- Build leadership impact reporting that distinguishes inputs, activities, outputs, outcomes and long-term impact.
- Complete partner/funder reporting, evidence exports and grant reporting.
- Invitation-first onboarding, email verification, password recovery/change and Google OIDC flows are implemented; configure and test the SMTP sender and Google OAuth credentials before claiming real email delivery or Google sign-in acceptance.
- Complete browser end-to-end tests, security/privacy/safeguarding review, observability, alerting, backup automation and restore drills.

## 8. Evidence and integrity

Website-reported impact metrics are source claims until independently validated. Website-listed people are not automatically active portal users. Website-listed partners are not automatically verified agreements. Imported publications are not automatically organisation-authored research. Provider ingestion does not equal scientific validation. Synthetic demo records must remain visibly labelled.

The platform will preserve source, period, method, owner, reviewer and evidence references for reported indicators.

## 9. Rollout

**A — Product completion:** research workflow, climate provider presentation, curriculum authoring and founder/admin acceptance.  
**B — Organisational validation:** reconcile people, programmes, publications, partner relationships, permissions and impact evidence.  
**C — Pilot:** onboard a small group of administrators, researchers, programme leads and learners; execute acceptance journeys.  
**D — Production:** security and safeguarding review, backup/restore validation, monitoring, operational handover and controlled launch.

## 10. Decisions requested

- Confirm the organisation's research and curriculum subject-matter leads.
- Confirm research governance and ethics approval responsibilities.
- Review the four proposed curriculum tracks and nominate independent reviewers.
- Validate partner relationships, public people profiles and image reuse permissions.
- Confirm the evidence, period and methodology behind public impact claims.
- Approve a pilot cohort and production acceptance criteria.

## Closing

Tell the story. Run the programmes. Organise the people. Connect the partners. Demonstrate the evidence.

The objective is a stronger organisation capable of turning research, youth leadership and climate action into measurable, accountable impact.


## Public climate intelligence — research context

The public climate hub now connects two separately governed evidence streams: provider-backed climate releases and published research outputs. An editorial climate insight can be published only when both linked records are public. The public card exposes its geography, indicator, evidence note, source research and underlying climate release. Retracting the climate release removes the insight from public discovery.

This creates a traceable path from provider evidence to research context without treating an association as causation. The public page shows an explicit empty state until a valid pair of published records exists; no synthetic insight is seeded.


## Learning and capacity-building — pilot content update

The learning workspace now has four substantive pilot tracks covering research methods, climate and health, youth climate stewardship, and Indigenous/community knowledge. The demo seed catalogue contains 86 lessons across 28 modules with learning outcomes, applied exercises, self-checks and official further reading, plus four formative quizzes. The learner classroom shows course scope, guided learning time and module completion.

Position this as a pilot curriculum prepared for review—not as an accredited qualification. Before cohort delivery, obtain research, clinical, safeguarding and community-lead review as appropriate. The default staging demo organisation is refreshed by the API container's idempotent seed command; other organisation slugs require an explicit seed operation.


## Latest staging release — learning curriculum pilot

**Release:** 28 November 2026 · staging commit `c379b20`

The expanded four-track learning curriculum pilot (28 modules and 86 lessons) is live on staging commit `ceaa2293`; both API and web services are deployed. The merged commit passed all six CI jobs: web, operations scripts, geospatial, and Python 3.11, 3.12 and 3.13. Render reports both services live. The API health check returned HTTP 200 in current service logs, and public course and climate-intelligence endpoints returned HTTP 200.

- Staging website: https://nextgen-web-upag.onrender.com
- API health: https://nextgen-api-au53.onrender.com/api/health

The live catalogue includes 86 source-linked pilot lessons across 28 modules, four formative quizzes and four private authoring drafts. It is a pilot curriculum pending organisational review, not accreditation. Infrastructure and API health are verified; a human browser-based visual and learner-flow acceptance pass remains part of the live demo checklist.


## Research workspace — public evidence library and study creation

The research workspace now brings the organisation's public website publication catalogue into the authenticated research environment as a clearly separated source library. Researchers can search the listed works and open their source/DOI links without treating a public listing as proof of organisational authorship or study linkage. The existing study registration flow remains the path for creating a new organisation-owned research record, with protocol and ethics controls preserved.

This increment is pending CI and staging verification. Demonstrate it only after the staging release is live and the researcher journey has been visually checked.


## Volunteer and careers access — staging journey

The public site exposes two separate application entry points: `/volunteer/apply` for volunteer and ambassador expressions of interest, and `/employment/apply` for employee-position expressions of interest. Both pages resolve the organisation through the shared public organisation configuration (the staging fallback is `next-gen-for-earth-demo`), rather than maintaining independent tenant slugs.

Applicants must sign in or create a portal account before submitting. Volunteer applicants select a currently planned or active programme; programme teams review each submission, and safeguarding/consent requirements remain a separate approval gate before participation or membership activation. Employment applications remain private and pending until an authorised organisation administrator reviews them; approval does not automatically publish a person's profile. These are application workflows, not automatic recruitment, appointment or volunteer clearance.


## Learner onboarding and cohort walkthrough

Staging now bootstraps four draft programme intakes alongside the four published learner pathways and four staff-editable curriculum drafts. The intake records are deliberately draft-only; use them to demonstrate cohort configuration and programme linkage, not to imply that safeguarding, consent or live-delivery readiness has been approved.


## Learner risk review and facilitator interventions — next release

The next learning-operations increment is being implemented on branch `feat/learning-risk-review-m170`. It adds cohort-configurable inactivity, repeated-absence and overdue-assessment signals; explicit `insufficient_data` handling; programme roll-ups; and staff-owned, audited follow-ups. The staff workspace supports assignment, due dates, progress, resolution and cancellation. These are advisory workflow signals only: no automated learner rejection, suspension, grading, eligibility change or notification is triggered. This increment is not yet merged or deployed; do not present it as a live staging capability until its CI and authenticated staging acceptance pass. See [the learner risk and intervention operating guide](learning/LEARNER_RISK_AND_INTERVENTIONS.md).

## Identity and learner experience — staging update

The staging portal now separates public course discovery from dedicated learner sign-in. Administrators can demonstrate learner progress using four synthetic learner journeys across four published curricula. The owner account has additive learner access without losing administrative privileges. Synthetic progress is illustrative only.

Secure onboarding is the next release: invitation-by-email, password setup, verified email, Google OIDC and account recovery. Real email and Google provider credentials remain deployment prerequisites.


## Live staging product snapshot — 28 November 2026

- **Public portal:** https://nextgen-web-upag.onrender.com/
- **API health:** https://nextgen-api-au53.onrender.com/api/health
- **Climate Intelligence:** https://nextgen-web-upag.onrender.com/climate-intelligence
- **Learner portal:** https://nextgen-web-upag.onrender.com/learners/
- **Dedicated learner sign-in:** https://nextgen-web-upag.onrender.com/learners/sign-in
- **Research workspace:** https://nextgen-web-upag.onrender.com/workspace/research
- **Climate Studio:** https://nextgen-web-upag.onrender.com/workspace/research/climate

The Render web and API services are live on staging deployment commit `efdb4216934f2510b32d76d8e28afb3ad8b885d8`. The API startup logs confirm demo bootstrap; the current staging seed contains 34 people, 9 partner records, 40 CMS entries (including 12 publications), 4 programmes, 4 learning pathways, 4 staff authoring drafts, owner learner access, 4 synthetic completed learner journeys and 2 published synthetic climate demo releases. Counts are staging records, not independently verified impact.

The M175 durable climate ingestion queue schema/API/worker implementation is deployed, but queue mode remains disabled until a dedicated Background Worker is separately provisioned and accepted. Use the bounded synchronous provider workflow for the demo. The two public climate releases are deterministic synthetic fixtures, not measured climate conditions, provider retrievals, forecasts or scientific findings.

The four-track curriculum is a substantive pilot (28 modules, 86 lessons, 4 formative quizzes) and requires subject-matter, clinical, safeguarding, accessibility and community review; it is not accredited training. SMTP delivery and Google OAuth require real deployment credentials and end-to-end acceptance.
