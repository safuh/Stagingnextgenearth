import Link from "next/link";

const steps = [
  {
    title: "1. Prepare a course",
    detail: "Choose or create a draft pathway, associate it with the right programme, then add ordered modules and lessons. Use clear learning outcomes, credible sources, accessible content and realistic durations.",
  },
  {
    title: "2. Review before publishing",
    detail: "Preview the complete learner journey, quiz instructions, resources and safeguarding requirements. Publish only after the authorised subject-matter and programme review is complete.",
  },
  {
    title: "3. Review applications",
    detail: "Open a published course, inspect the application queue and make a documented approval decision. Application is not the same as approved enrolment.",
  },
  {
    title: "4. Run the cohort",
    detail: "Assign approved learners to a correctly configured cohort. Confirm facilitator readiness, consent, accessibility, safeguarding and communications before opening a real intake.",
  },
  {
    title: "5. Support learning",
    detail: "Review progress, submissions, attendance and mentorship. Use risk signals as advisory evidence only; assign and track human-owned follow-up actions where appropriate.",
  },
  {
    title: "6. Close and evidence outcomes",
    detail: "Evaluate submissions, verify completion conditions, review certificate status and report unique learners separately from enrolment and activity counts.",
  },
];

export default function LearningGuidePage() {
  return (
    <main className="workspace-shell">
      <header className="workspace-topbar">
        <Link className="brand" href="/workspace"><span className="brand-mark">N</span><span>nextgen<span className="brand-light">for</span>earth</span></Link>
        <Link className="workspace-signout" href="/workspace/learning-admin">Back to learning admin</Link>
      </header>
      <section className="workspace-content">
        <p className="eyebrow">OPERATIONS PLAYBOOK · LEARNING</p>
        <h1 className="workspace-title">Run a learning <em>programme.</em></h1>
        <p className="workspace-muted">A practical sequence for curriculum authors, programme managers and facilitators. Follow the stages in order; publishing, admissions and cohort activation are separate decisions.</p>
        <div className="staff-grid" aria-label="Learning workflow stages">
          <article><strong>06</strong><span>Operational stages</span></article>
          <article><strong>01</strong><span>Course owner per pathway</span></article>
          <article><strong>Human</strong><span>Review and approval gates</span></article>
        </div>
        <section className="staff-card">
          <p className="eyebrow">END-TO-END WORKFLOW</p>
          <h2>From draft to learner outcomes</h2>
          <ol className="workspace-guide-steps">
            {steps.map((step) => <li key={step.title}><h3>{step.title}</h3><p>{step.detail}</p></li>)}
          </ol>
        </section>
        <section className="staff-card">
          <p className="eyebrow">QUICK ACCESS</p>
          <h2>Open the relevant workspace</h2>
          <div className="staff-actions">
            <Link className="secondary-action" href="/workspace/learning-admin">Course authoring and learner operations</Link>
            <Link className="secondary-action" href="/workspace/learning-admin/interventions">Learner support and interventions</Link>
            <Link className="secondary-action" href="/learners">Published learner catalogue</Link>
            <Link className="secondary-action" href="/learners/sign-in">Learner sign-in</Link>
          </div>
        </section>
        <section className="staff-card">
          <p className="eyebrow">IMPORTANT BOUNDARIES</p>
          <h2>Before activating a real cohort</h2>
          <ul>
            <li>Obtain subject-matter and programme-owner review of all curriculum content.</li>
            <li>Complete safeguarding, consent, accessibility and facilitator-readiness checks.</li>
            <li>Keep demo learners and draft intakes clearly labelled as synthetic staging fixtures.</li>
            <li>Do not describe platform completion certificates as professional accreditation.</li>
            <li>For a published course, create a curriculum revision, edit its draft snapshot, submit it for review, record an approval or request changes, then publish only the approved revision. Existing enrolments remain on their pinned version; new applications use the latest published revision.</li>
            <li>Authenticated end-to-end staff/learner acceptance and accessibility review remain outstanding. Treat the staging workflow as implemented but not yet fully accepted for a live intake.</li>
          </ul>
        </section>
        <p className="workspace-muted">For the full cross-platform tutorial, use the repository guide: <code>docs/PLATFORM_TUTORIAL_GUIDE.md</code>. For a live showcase, follow <code>docs/pitch/PRESENTATION_WORKFLOW.md</code>.</p>
      </section>
    </main>
  );
}
