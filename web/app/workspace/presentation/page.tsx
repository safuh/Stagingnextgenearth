import Link from "next/link";

const runOfShow = [
  ["00:00–01:00", "Mission and public portal", "Establish the mission and show the public programme catalogue."],
  ["01:00–02:30", "Climate intelligence", "Show methodology and source provenance. Explicitly identify synthetic staging fixtures."],
  ["02:30–04:00", "Research governance", "Show a source-listed publication and the study, protocol and dataset review path."],
  ["04:00–05:30", "Climate Studio", "Show bounded ingestion and review gates. Claim live data only after a successful provider request."],
  ["05:30–07:30", "Learning", "Show the learner catalogue/classroom, then staff authoring, enrolment and progress."],
  ["07:30–09:30", "Organisation operations", "Show people, partners, programmes and governance controls."],
  ["09:30–11:00", "Evidence and accountability", "Show audit history and distinguish operational counts from verified outcomes."],
  ["11:00–12:00", "Pilot decision", "Ask for named owners, reviewers, data validation and a controlled pilot scope."],
];

export default function PresentationWorkflowPage() {
  return (
    <main className="workspace-shell">
      <header className="workspace-topbar">
        <Link className="brand" href="/workspace"><span className="brand-mark">N</span><span>nextgen<span className="brand-light">for</span>earth</span></Link>
        <Link className="workspace-signout" href="/workspace">Back to workspace</Link>
      </header>
      <section className="workspace-content">
        <p className="eyebrow">DEMONSTRATION OPERATIONS</p>
        <h1 className="workspace-title">Present with <em>evidence.</em></h1>
        <p className="workspace-muted">A repeatable 12-minute product demonstration. Use the live staging build as the source of truth and state clearly what is synthetic, imported, provisional or not yet accepted.</p>
        <div className="staff-grid" aria-label="Presentation formats">
          <article><strong>07 min</strong><span>Executive introduction</span></article>
          <article><strong>12 min</strong><span>Product demonstration</span></article>
          <article><strong>20 min</strong><span>Guided walkthrough</span></article>
        </div>
        <section className="staff-card">
          <p className="eyebrow">12-MINUTE RUN OF SHOW</p>
          <h2>Live demonstration sequence</h2>
          <ol className="workspace-guide-steps">
            {runOfShow.map(([time, title, detail]) => <li key={time}><p className="eyebrow">{time}</p><h3>{title}</h3><p>{detail}</p></li>)}
          </ol>
        </section>
        <section className="staff-card">
          <p className="eyebrow">PRE-FLIGHT CHECK</p>
          <h2>Before sharing the screen</h2>
          <ul>
            <li>Verify the staging commit, deployment status, public website and API health.</li>
            <li>Test each route with the dedicated staging account and confirm the required role.</li>
            <li>Verify course, research and climate records that will be shown; prepare a dated screenshot fallback.</li>
            <li>Close unrelated tabs and hide notifications, secrets, private identifiers and invitation URLs.</li>
            <li>Assign a presenter, platform operator, evidence owner and note taker.</li>
          </ul>
        </section>
        <section className="staff-card">
          <p className="eyebrow">CLAIMS CONTROL</p>
          <h2>Say exactly what the platform proves</h2>
          <ul>
            <li>Staging climate series are synthetic fixtures, not measured conditions, forecasts or scientific findings.</li>
            <li>Seeded learner journeys are demonstration records, not real participants or impact evidence.</li>
            <li>Imported publications and partner prospects are not automatically organisation-authored research or verified agreements.</li>
            <li>The pilot curriculum is not accredited training and remains subject to organisational review.</li>
            <li>Google sign-in still requires interactive acceptance; SMTP delivery is not configured.</li>
            <li>The climate queue worker is not provisioned and queue mode remains disabled.</li>
          </ul>
        </section>
        <section className="staff-card">
          <p className="eyebrow">CLOSE AND FOLLOW UP</p>
          <h2>Ask for a controlled pilot decision</h2>
          <p>Confirm the pilot programme, curriculum reviewers, safeguarding owner, partner/evidence owners, climate data sources and publication authority. Capture each decision with one accountable owner, due date and required evidence.</p>
          <div className="staff-actions">
            <Link className="secondary-action" href="/workspace/learning-admin">Open learning operations</Link>
            <Link className="secondary-action" href="/workspace/research">Open research workspace</Link>
            <Link className="secondary-action" href="/workspace/research/climate">Open Climate Studio</Link>
          </div>
        </section>
        <p className="workspace-muted">Full operator runbook: <code>docs/pitch/PRESENTATION_WORKFLOW.md</code>. Full platform tutorial: <code>docs/PLATFORM_TUTORIAL_GUIDE.md</code>.</p>
      </section>
    </main>
  );
}
