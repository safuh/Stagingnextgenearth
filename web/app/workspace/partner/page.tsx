"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { apiGet, clearSession, hasSession } from "@/lib/api";

interface Organization { id: string; name: string; country_code: string; }
interface Membership { role: string; roles?: string[]; status: string; }
interface Programme { id: string; title: string; summary: string | null; status: string; start_date: string | null; end_date: string | null; }
interface Indicator { title: string; unit: string; direction: string; baseline_value: number | null; target_value: number | null; latest_value: number | null; period_start: string | null; period_end: string | null; progress_percent: number | null; }
interface Participation { participant_group: string; participant_count: number; period_start: string; period_end: string; }
interface PartnerReport { programme_id: string; programme_title: string; programme_status: string; indicators: Indicator[]; participation: Participation[]; }
interface FunderBudgetLine { id: string; name: string; programme_id: string | null; currency: string; budget_amount: string; expenditure_amount: string; remaining_amount: string; }
interface FunderDeliverable { id: string; programme_id: string; programme_title: string; title: string; due_date: string | null; status: string; submitted_at: string | null; reviewed_at: string | null; }
interface FunderAward { id: string; title: string; award_reference: string | null; currency: string; award_amount: string; status: string; start_date: string | null; end_date: string | null; reporting_deadline: string | null; pledged_amount: string; committed_amount: string; expenditure_amount: string; budgeted_amount: string; unallocated_amount: string; budget_lines: FunderBudgetLine[]; deliverables: FunderDeliverable[]; }
interface FunderReport { partner_id: string; partner_name: string; awards: FunderAward[]; }
interface PartnerAgreement { id: string; reference: string; title: string; agreement_type: string; status: string; currency: string | null; value: string | null; start_date: string | null; end_date: string | null; }
interface PartnerAgreementSummary { partner_id: string; partner_name: string; agreements: PartnerAgreement[]; }

export default function PartnerWorkspacePage() {
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [organizationId, setOrganizationId] = useState("");
  const [membership, setMembership] = useState<Membership | null>(null);
  const [programmes, setProgrammes] = useState<Programme[]>([]);
  const [reports, setReports] = useState<Record<string, PartnerReport>>({});
  const [reportErrors, setReportErrors] = useState<Record<string, string>>({});
  const [funderReports, setFunderReports] = useState<FunderReport[]>([]);
  const [funderReportError, setFunderReportError] = useState("");
  const [agreements, setAgreements] = useState<PartnerAgreementSummary[]>([]);
  const [reportsLoading, setReportsLoading] = useState(false);
  const [exporting, setExporting] = useState<string | null>(null);
  const [exportError, setExportError] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!hasSession()) { setError("Your sign-in session is unavailable. Please sign in again."); setLoading(false); return; }
    apiGet<Organization[]>("/organizations").then((items) => { setOrganizations(items); if (items[0]) setOrganizationId(items[0].id); })
      .catch((cause: unknown) => setError(cause instanceof Error ? cause.message : "Unable to load organisations."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!organizationId) return;
    let active = true;
    setMembership(null); setProgrammes([]); setReports({}); setReportErrors({}); setFunderReports([]); setFunderReportError(""); setAgreements([]); setReportsLoading(false); setError("");
    Promise.all([
      apiGet<Membership>("/organizations/" + organizationId + "/memberships/me"),
      apiGet<Programme[]>("/organizations/" + organizationId + "/programmes"),
    ]).then(async ([member, items]) => {
      if (!active) return;
      const roles = member.roles ?? [member.role];
      const hasPartnerRole = roles.includes("institutional_partner");
      const hasFunderRole = roles.includes("funder");
      if ((!hasPartnerRole && !hasFunderRole) || member.status !== "active") {
        setError("This portal is available to active, explicitly linked institutional partners and funders."); return;
      }
      setMembership(member); setProgrammes(items);
      setReportsLoading(items.length > 0);
      const fundingTask = hasFunderRole
        ? apiGet<FunderReport[]>("/organizations/" + organizationId + "/funding/partner-report")
            .catch((cause: unknown) => { if (active) setFunderReportError(cause instanceof Error ? cause.message : "Funder reporting is unavailable."); return []; })
        : Promise.resolve([] as FunderReport[]);
      const agreementsTask = apiGet<PartnerAgreementSummary[]>("/organizations/" + organizationId + "/partner-portal/agreements").catch(() => []);
      const resultsTask = Promise.all(items.map(async (programme) => {
        try {
          const report = await apiGet<PartnerReport>("/organizations/" + organizationId + "/programmes/" + programme.id + "/partner-reporting");
          return { programmeId: programme.id, report };
        } catch (cause) {
          return {
            programmeId: programme.id,
            error: cause instanceof Error ? cause.message : "Unable to load this programme report.",
          };
        }
      }));
      const [funding, agreementRows, results] = await Promise.all([fundingTask, agreementsTask, resultsTask]);
      if (active) {
        setFunderReports(funding);
        setAgreements(agreementRows);
        const successful = results.filter(
          (item): item is { programmeId: string; report: PartnerReport } => "report" in item,
        );
        const failed = results.filter(
          (item): item is { programmeId: string; error: string } => "error" in item,
        );
        setReports(Object.fromEntries(successful.map(({ programmeId, report }) => [programmeId, report])));
        setReportErrors(Object.fromEntries(failed.map(({ programmeId, error: message }) => [programmeId, message])));
        setReportsLoading(false);
      }
    }).catch((cause: unknown) => {
      if (active) setError(cause instanceof Error ? cause.message : "Unable to load partner reporting.");
    });
    return () => { active = false; };
  }, [organizationId]);

  async function downloadReport(path: string, filename: string) {
    setExporting(path);
    setExportError("");
    try {
      const response = await fetch("/api/backend" + path, {
        credentials: "same-origin",
        cache: "no-store",
        headers: { Accept: "text/csv" },
      });
      if (!response.ok) {
        let message = "Report export failed (" + response.status + ").";
        try {
          const body = await response.json() as { detail?: string };
          message = body.detail ?? message;
        } catch { /* keep the status-based message */ }
        throw new Error(message);
      }
      const url = URL.createObjectURL(await response.blob());
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(url);
    } catch (cause) {
      setExportError(cause instanceof Error ? cause.message : "Unable to export this report.");
    } finally {
      setExporting(null);
    }
  }

  if (loading) return <main className="workspace-shell"><p>Loading partner workspace…</p></main>;
  const isFunder = Boolean(membership?.roles?.includes("funder") || membership?.role === "funder");
  const reportList = Object.values(reports);
  const reportedCohortCountSum = reportList.flatMap((report) => report.participation).reduce((sum, row) => sum + row.participant_count, 0);
  const indicatorCount = reportList.reduce((sum, report) => sum + report.indicators.length, 0);
  const cohortCount = reportList.reduce((sum, report) => sum + report.participation.length, 0);

  return <main className="workspace-shell">
    <header className="workspace-topbar">
      <Link className="brand" href="/"><span className="brand-mark">N</span><span>nextgen<span className="brand-light">for</span>earth</span></Link>
      <button className="workspace-signout" onClick={() => { clearSession(); window.location.assign("/"); }}>Sign out</button>
    </header>
    <section className="workspace-content">
      <p className="eyebrow">{isFunder ? "FUNDER PORTAL" : "INSTITUTIONAL PARTNER PORTAL"}</p>
      <h1 className="workspace-title">{isFunder ? <>Funding accountability.<br /><em>Evidence-led delivery.</em></> : <>Shared goals.<br /><em>Measured impact.</em></>}</h1>
      <p className="workspace-intro">{isFunder ? "Review only the grants, approved budgets, commitments and programme evidence linked to your funder identity." : "Read-only programme delivery, outcome indicators and privacy-filtered cohort reporting."}</p>
      {error && <p className="workspace-error" role="alert">{error}</p>}
      {organizations.length > 0 && <>
        <label className="org-label" htmlFor="partner-organization">Active organisation</label>
        <select id="partner-organization" value={organizationId} onChange={(event) => setOrganizationId(event.target.value)}>
          {organizations.map((org) => <option key={org.id} value={org.id}>{org.name} · {org.country_code}</option>)}
        </select>
      </>}
      {membership && <>
        <section className="role-workspace"><div><span className="eyebrow">PARTNER ACCESS</span><h2>{isFunder ? "Funding partner" : "Institutional partner"}</h2><p>Access is restricted to verified partner records explicitly linked to this account. Volunteer applications, learner records, small cohorts and reporter identities are excluded.</p></div><div className="role-workspace-links"><Link href="/workspace">Organisation workspace →</Link></div></section>
        {isFunder && <section className="research-section"><div className="section-heading"><div><p className="eyebrow">GRANTS & ACCOUNTABILITY</p><h2>Funding portfolio</h2></div><button className="secondary-action" disabled={Boolean(exporting)} onClick={() => void downloadReport("/organizations/" + organizationId + "/funding/partner-report.csv", "funder-portfolio-report.csv")}>{exporting?.includes("partner-report.csv") ? "Preparing CSV…" : "Export funder report"}</button></div>
          {funderReportError && <p className="workspace-error" role="status">Funding report unavailable: {funderReportError}</p>}
          {funderReports.length === 0 && !funderReportError ? <p className="workspace-muted">No active or completed awards are linked to this funder record yet.</p> :
            <div className="research-record-grid">{funderReports.map((partnerReport) => <article className="research-record" key={partnerReport.partner_id}>
              <div className="research-record-top"><span className="status-chip">Verified funder</span><span>{partnerReport.awards.length} awards</span></div><h3>{partnerReport.partner_name}</h3>
              {partnerReport.awards.map((award) => <div className="partner-indicator" key={award.id}>
                <strong>{award.title}</strong><span>{award.currency} {Number(award.award_amount).toLocaleString()} · {award.status}</span>
                <small>Pledged: {Number(award.pledged_amount).toLocaleString()} · Committed: {Number(award.committed_amount).toLocaleString()} · Expenditure: {Number(award.expenditure_amount).toLocaleString()}</small>
                <small>Budgeted: {Number(award.budgeted_amount).toLocaleString()} · Unallocated: {Number(award.unallocated_amount).toLocaleString()} · Reporting deadline: {award.reporting_deadline ?? "Not set"}</small>
                {award.budget_lines.map((line) => <small key={line.id}>{line.name}: budget {Number(line.budget_amount).toLocaleString()}, spent {Number(line.expenditure_amount).toLocaleString()}, remaining {Number(line.remaining_amount).toLocaleString()} {line.currency}</small>)}
                {award.deliverables.length > 0 && <div className="partner-funder-deliverables"><strong>Programme deliverables</strong>{award.deliverables.map((item) => <small key={item.id}>{item.programme_title}: {item.title} · {item.status} · due {item.due_date ?? "date not set"}</small>)}</div>}
              </div>)}
            </article>)}</div>}
          <p className="workspace-muted">Pledges, commitments and recorded expenditure are separate ledger categories. Commitments are not cash disbursements. Values are shown in each award&apos;s currency and are not combined across currencies.</p>
        </section>}
        {exportError && <p className="workspace-error" role="alert">{exportError}</p>}
        <section className="research-section"><div className="section-heading"><div><p className="eyebrow">AGREEMENTS & COMMITMENTS</p><h2>Partnership agreements</h2></div></div>
          {agreements.every((item) => item.agreements.length === 0) ? <p className="workspace-muted">No approved or signed agreements are available for these partner records.</p> :
            <div className="research-record-grid">{agreements.map((item) => <article className="research-record" key={item.partner_id}><h3>{item.partner_name}</h3>
              {item.agreements.map((agreement) => <div className="partner-indicator" key={agreement.id}><strong>{agreement.title}</strong><span>{agreement.reference} · {agreement.agreement_type.replaceAll("_", " ")} · {agreement.status}</span><small>{agreement.start_date ?? "Start date not set"} – {agreement.end_date ?? "No end date"}{agreement.value !== null ? " · " + (agreement.currency ?? "") + " " + Number(agreement.value).toLocaleString() : ""}</small></div>)}
            </article>)}</div>}
        </section>
        <div className="research-metrics" aria-label="Partner reporting summary">
          <article><span>Programmes</span><strong>{programmes.length}</strong></article>
          <article><span>Reported indicators</span><strong>{indicatorCount}</strong></article>
          <article><span>Reported cohort-count sum</span><strong>{reportedCohortCountSum.toLocaleString()}</strong><p>Counts across reporting periods; not unique people.</p></article>
          <article><span>Eligible cohort reports</span><strong>{cohortCount}</strong></article>
        </div>
        <section className="research-section"><div className="section-heading"><div><p className="eyebrow">DELIVERY & OUTCOMES</p><h2>Programme reporting</h2></div></div>
          {programmes.length === 0 ? <p className="workspace-muted">No programmes are available in this organisation.</p> :
            <div className="research-record-grid">{programmes.map((programme) => {
              const report = reports[programme.id];
              return <article className="research-record" key={programme.id}>
                <div className="research-record-top"><span className="status-chip">{programme.status}</span><span>{reportErrors[programme.id] ? "Report unavailable" : reportsLoading ? "Loading report…" : `${report ? report.participation.length : 0} eligible cohort reports`}</span></div>
                <h3>{programme.title}</h3><p>{programme.summary || "No programme summary has been published."}</p>
                {report && <button className="secondary-action" disabled={Boolean(exporting)} onClick={() => void downloadReport("/organizations/" + organizationId + "/programmes/" + programme.id + "/partner-reporting.csv", "programme-report-" + programme.id + ".csv")}>{exporting?.includes(programme.id) ? "Preparing CSV…" : "Export programme report"}</button>}
                {reportErrors[programme.id] && <p className="workspace-error" role="status">Programme report unavailable: {reportErrors[programme.id]}</p>}
                <h4>Indicators</h4>
                {reportsLoading && !report && !reportErrors[programme.id] ? <p className="workspace-muted">Loading indicator and participation data…</p> : !reportErrors[programme.id] && (!report || report.indicators.length === 0) ? <p>No indicators have been reported.</p> : report?.indicators.map((row) => <div className="partner-indicator" key={row.title}>
                  <strong>{row.title}</strong>
                  <span>{row.latest_value !== null ? row.latest_value.toLocaleString() + " " + row.unit + " · " + row.period_start + " to " + row.period_end : "No measurement reported"}</span>
                  {row.target_value !== null && <small>Target: {row.target_value.toLocaleString()} {row.unit}{row.progress_percent !== null ? " · " + row.progress_percent + "% progress" : ""}</small>}
                </div>)}
                <h4>Aggregate participation</h4>
                {reportErrors[programme.id] ? null : reportsLoading && !report ? <p className="workspace-muted">Participation report is loading…</p> : !report || report.participation.length === 0 ? <p>No cohort totals meet the minimum reporting threshold.</p> :
                  <div className="partner-participation">{report.participation.map((row, index) => <div key={row.participant_group + row.period_start + index}>
                    <strong>{row.participant_group.replace(/_/g, " ")}</strong><span>{row.participant_count.toLocaleString()}</span><small>{row.period_start} to {row.period_end}</small>
                  </div>)}</div>}
              </article>;
            })}</div>}
        </section>
        <p className="workspace-muted">Reports are supplied by programme teams and are not independently verified by this dashboard. Request corrections from the programme owner.</p>
      </>}
    </section>
  </main>;
}
