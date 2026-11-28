# NextGen For Earth — Leadership presentation brief

**Presentation date:** 28 November 2026  
**Environment:** live Render staging  
**Positioning:** a connected organisational operating platform for climate action, research, learning and accountable programme delivery.

## 90-second opening

NextGen For Earth has a clear mission and a public story spanning research capacity, healthcare worker training, youth climate stewardship and Indigenous knowledge. The product we are demonstrating connects that mission to the work behind it.

The public website is connected to an organisation workspace where authorised teams manage people, partner relationships, programmes, learning, research, climate data and publication approvals. This is not a static website mock-up: the staging environment is deployed, populated and includes role-aware operational journeys.

The learning experience has four substantive pilot pathways, 28 modules and 86 lessons, with quizzes and learner progress. The research workspace connects source-listed publications to governed study, protocol, dataset and analysis records. Climate Intelligence provides a public evidence catalogue and methodology experience, while Climate Studio separates provider ingestion, quality review and public release approval. The staging climate showcase uses clearly disclosed synthetic rainfall and temperature fixtures so the complete public experience can be demonstrated without pretending that synthetic values are observations.

Our proposition is straightforward: one governed operating layer to coordinate delivery, preserve evidence and make progress easier to explain to leadership and partners.

## Product proof points

| Capability | What to show | Integrity boundary |
|---|---|---|
| Public platform | Mission, programmes, research catalogue, climate hub, opportunities | Website claims and imported records are not audited outcomes |
| Organisation operations | Admin overview, people, partners, programmes, CMS and audit controls | Imported partner prospects are not verified agreements |
| Learning | Four published pathways, 28 modules, 86 lessons, four quizzes, learner classroom | Pilot content is not accredited; synthetic learners are not participants |
| Research | 12 source-listed publications, study registry, protocol/ethics, datasets and evidence ledger | Website catalogue records are not organisation-authored studies |
| Climate intelligence | Public releases, methodology, source register, regional comparisons | Two published staging releases are deterministic synthetic fixtures |
| Climate Studio | Bounded provider workflow, sample inspection, quality review and release gates | Queue worker is not provisioned; queue mode remains disabled |
| Field data | ODK Central configuration, mapping and sync history | Use simulator only when live non-production Central is unavailable; label synthetic |
| Identity | Dedicated learner sign-in, invitation acceptance and role-scoped workspace | SMTP and Google OAuth credentials still require live acceptance |

## 12-minute live demonstration

1. **00:00–01:00 — Public proposition.** Open the homepage. Explain the four pillars and move to the climate and research links.
2. **01:00–02:30 — Public climate intelligence.** Open `/climate-intelligence`. Show the catalogue, rainfall/temperature release detail, regional comparison, source/methodology and data limitations. Say explicitly: “These two published staging series are deterministic synthetic fixtures. They demonstrate the product experience; they are not measured conditions, provider data, forecasts or scientific findings.”
3. **02:30–04:00 — Research workspace.** Open `/workspace/research`. Show the 12-entry public-source catalogue, search/filter and provenance. Distinguish imported website references from study-linked publications. Open study governance/evidence ledger and explain concept → protocol/ethics → dataset review → reproducible analysis → publication.
4. **04:00–05:30 — Climate Studio.** Open `/workspace/research/climate`. Show bounded CHIRPS provider-run workflow, inspection and independent quality/release gates. Do not claim a live provider result unless the run actually succeeded. Explain that the durable queue implementation is deployed but disabled pending a separate worker.
5. **05:30–07:30 — Learning.** Open `/learners`, then `/learners/sign-in`. Show four published pathways and a course/classroom. In the staff learning workspace, show the four synthetic completed journeys across different curricula. State that these are non-loginable reporting fixtures and not real learners or outcome evidence.
6. **07:30–09:30 — People and delivery.** Show admin overview, programme records, people directory, partner governance, volunteer/employment application routes and role-aware membership. Explain review and safeguarding gates.
7. **09:30–11:00 — Governance and reporting.** Show CMS review/publish controls, audit history and leadership indicators. Distinguish operational counts from verified impact.
8. **11:00–12:00 — Close and decision.** Ask for named subject-matter reviewers, data owners, partner/evidence validation, and approval of a controlled pilot cohort.

## Direct staging links

- Public portal: https://nextgen-web-upag.onrender.com/
- Climate Intelligence: https://nextgen-web-upag.onrender.com/climate-intelligence
- Research: https://nextgen-web-upag.onrender.com/research
- Learner catalogue: https://nextgen-web-upag.onrender.com/learners
- Learner sign-in: https://nextgen-web-upag.onrender.com/learners/sign-in
- Research workspace: https://nextgen-web-upag.onrender.com/workspace/research
- Climate Studio: https://nextgen-web-upag.onrender.com/workspace/research/climate
- API health: https://nextgen-api-au53.onrender.com/api/health

## Presenter guardrails

- Never call synthetic climate fixtures live observations, forecasts or scientific findings.
- Never call website-reported impact numbers independently audited.
- Never call an imported partner listing a signed or verified partnership.
- Never call pilot curriculum accredited or fully approved.
- Never use synthetic `.test` learners as actual participants.
- Do not claim live SMTP delivery, Google sign-in, ODK Central, or provider ingestion unless that exact integration is configured and accepted in the demonstration environment.
- Do not claim queued climate jobs are executing; the dedicated worker is not provisioned and queue mode is disabled.

## Close

“NextGen For Earth is moving from fragmented public information and operational records toward one connected platform: people and programmes are coordinated, learning is structured, research is governed, climate information is traceable, and public reporting has an evidence path. The next step is a controlled organisational pilot with named owners and reviewers.”
