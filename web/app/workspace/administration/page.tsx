"use client";

import Link from "next/link";
import { FormEvent, useCallback, useEffect, useState } from "react";
import { apiDelete, apiGet, apiPatch, apiPost, clearSession, hasSession } from "@/lib/api";
import { resolveInitialOrganisationId } from "@/lib/organisation-onboarding";

interface Organization { id: string; name: string; slug: string; country_code: string }
interface Membership {
  id: string; organization_id: string; user_id: string; identifier?: string | null;
  role: "admin" | "founder" | "executive" | "employee" | "programme_manager" | "researcher" | "youth_volunteer" | "institutional_partner" | "funder" | "learner";
  roles?: Membership["role"][];
  status: "invited" | "active" | "suspended";
}
interface AuditEvent {
  id: string; action: string; actor_user_id: string; subject_user_id: string | null;
  changes: Record<string, unknown>; created_at: string;
}
interface OnboardingInvitation {
  id: string; email: string; roles: string[]; status: string;
  expires_at: string; created_at: string; invitation_url?: string | null;
}
interface AdministrationSummary {
  organization_id: string; organization_name: string; owner_user_id: string; created_at: string;
}
type InvitableRole = "admin" | "programme_manager" | "employee" | "researcher" | "youth_volunteer" | "institutional_partner" | "funder" | "learner" | "founder" | "executive";

export default function AdministrationPage() {
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [organizationId, setOrganizationId] = useState("");
  const [membership, setMembership] = useState<Membership | null>(null);
  const [members, setMembers] = useState<Membership[]>([]);
  const [onboardingInvitations, setOnboardingInvitations] = useState<OnboardingInvitation[]>([]);
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [administration, setAdministration] = useState<AdministrationSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [accessLoading, setAccessLoading] = useState(true);
  const [busyId, setBusyId] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [invitationLink, setInvitationLink] = useState("");

  const refresh = useCallback(async (id: string) => {
    const mine = await apiGet<Membership>(`/organizations/${id}/memberships/me`);
    setMembership(mine);
    if (!(mine.roles ?? [mine.role]).some((role) => ["admin", "founder", "executive"].includes(role))) {
      setMembers([]);
      setEvents([]);
      setAdministration(null);
      setAccessLoading(false);
      return;
    }
    const [memberRows, auditRows, adminSummary, invitationRows] = await Promise.all([
      apiGet<Membership[]>(`/organizations/${id}/memberships`),
      apiGet<AuditEvent[]>(`/organizations/${id}/audit-events?limit=100`),
      apiGet<AdministrationSummary>(`/organizations/${id}/administration-summary`),
      apiGet<OnboardingInvitation[]>(`/organizations/${id}/onboarding-invitations`),
    ]);
    setMembers(memberRows);
    setOnboardingInvitations(invitationRows);
    setEvents(auditRows);
    setAdministration(adminSummary);
    setAccessLoading(false);
  }, []);

  useEffect(() => {
    if (!hasSession()) {
      setError("Your sign-in session is not available. Please sign in again.");
      setLoading(false);
      return;
    }
    apiGet<Organization[]>("/organizations")
      .then((items) => {
        setOrganizations(items);
        const requestedId = new URLSearchParams(window.location.search).get("organization_id");
        const selectedId = resolveInitialOrganisationId(items, requestedId);
        if (selectedId) setOrganizationId(selectedId);
        else { setError("No active organisation membership was found."); setAccessLoading(false); }
      })
      .catch((cause: unknown) => setError(cause instanceof Error ? cause.message : "Unable to load organisations."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!organizationId) return;
    let active = true;
    setError("");
    setAccessLoading(true);
    refresh(organizationId).catch((cause: unknown) => {
      if (active) {
        setError(cause instanceof Error ? cause.message : "Unable to load administration data.");
        setAccessLoading(false);
      }
    });
    return () => { active = false; };
  }, [organizationId, refresh]);

  async function perform(key: string, message: string, work: () => Promise<unknown>) {
    setBusyId(key); setError(""); setNotice("");
    try {
      await work();
      await refresh(organizationId);
      setNotice(message);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "The administration action failed.");
    } finally {
      setBusyId("");
    }
  }

  async function invite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const identifier = String(data.get("identifier") ?? "").trim();
    const role = String(data.get("role") ?? "") as InvitableRole;
    setBusyId("invite"); setError(""); setNotice(""); setInvitationLink("");
    try {
      const invitation = await apiPost<Membership>(
        `/organizations/${organizationId}/memberships`,
        { identifier, role },
      );
      await refresh(organizationId);
      const url = new URL("/workspace/accept-invitation", window.location.origin);
      url.searchParams.set("organization_id", organizationId);
      url.searchParams.set("invitation_id", invitation.id);
      setInvitationLink(url.toString());
      setNotice(`Invitation created for ${identifier}. Share the acceptance link with that account holder.`);
      form.reset();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to create invitation.");
    } finally {
      setBusyId("");
    }
  }

  async function inviteNewPerson(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const email = String(data.get("email") ?? "").trim();
    const roles = data.getAll("new_roles").map(String);
    const expiresInHours = Number(data.get("expires_in_hours") ?? 168);
    const programmeId = String(data.get("programme_id") ?? "").trim();
    const courseId = String(data.get("course_id") ?? "").trim();
    const cohortId = String(data.get("cohort_id") ?? "").trim();
    const message = String(data.get("message") ?? "").trim();
    setBusyId("new-invite"); setError(""); setNotice(""); setInvitationLink("");
    try {
      const invitation = await apiPost<OnboardingInvitation>(
        `/organizations/${organizationId}/onboarding-invitations`,
        { email, roles, expires_in_hours: expiresInHours,
          ...(programmeId ? { programme_id: programmeId } : {}),
          ...(courseId ? { course_id: courseId } : {}),
          ...(cohortId ? { cohort_id: cohortId } : {}),
          ...(message ? { message } : {}) },
      );
      await refresh(organizationId);
      if (invitation.invitation_url) setInvitationLink(invitation.invitation_url);
      setNotice(invitation.status === "delivered"
        ? `Invitation email sent to ${email}. The recipient can create a password from the secure one-time link.`
        : invitation.status === "manual_link_ready"
          ? `Email delivery is not configured. Copy the staging-only one-time link below and send it only to ${email}.`
          : `Invitation for ${email} is recorded but email delivery is pending. Configure the email provider and resend it.`);
      form.reset();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to send the invitation.");
    } finally { setBusyId(""); }
  }

  async function updateRoles(event: FormEvent<HTMLFormElement>, item: Membership) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const roles = Array.from(new Set([item.role, ...data.getAll("roles").map(String)]));
    await perform(item.id, "Role assignments updated.", () =>
      apiPatch(`/organizations/${organizationId}/memberships/${item.id}/roles`, { roles }));
  }

  async function transferOwnership(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const userId = String(data.get("user_id") ?? "").trim();
    if (!window.confirm("Transfer organisation ownership to this active member? This changes both owners' roles.")) return;
    await perform("ownership", "Ownership transfer completed.", () =>
      apiPost(`/organizations/${organizationId}/ownership-transfer`, { new_owner_user_id: userId }));
    form.reset();
  }

  if (loading) return <main className="workspace-shell"><p>Loading organisation administration…</p></main>;

  return (
    <main className="workspace-shell">
      <header className="workspace-topbar">
        <Link className="brand" href="/workspace"><span className="brand-mark">N</span><span>nextgen<span className="brand-light">for</span>earth</span></Link>
        <button className="workspace-signout" onClick={() => { clearSession(); window.location.assign("/"); }}>Sign out</button>
      </header>
      <section className="workspace-content admin-workspace-content">
        <div className="admin-page-heading">
          <div>
            <p className="eyebrow">ORGANISATION GOVERNANCE</p>
            <h1 className="workspace-title">Administration <em>workspace.</em></h1>
            <p className="workspace-muted">A single control centre for people, partnerships, programmes, content and organisational accountability.</p>
          </div>
          <Link className="admin-back-link" href="/workspace">← Workspace home</Link>
        </div>
        <div className="admin-navigation-heading">
          <div><p className="eyebrow">MANAGEMENT AREAS</p><h2>Organisation operations</h2></div>
          <span>Choose an area to manage</span>
        </div>
        <nav className="admin-section-nav" aria-label="Administration sections">
          <Link className="admin-section-link organisation-create-nav" href="/workspace/organisations/new"><span className="admin-section-number">＋</span><span className="admin-section-copy"><strong>Create organisation</strong><small>Set up a new organisation workspace</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/overview"><span className="admin-section-number">01</span><span className="admin-section-copy"><strong>Executive overview</strong><small>Governance snapshot and reporting</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/people"><span className="admin-section-number">02</span><span className="admin-section-copy"><strong>People directory</strong><small>Profiles, roles and team records</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/partners"><span className="admin-section-number">03</span><span className="admin-section-copy"><strong>Institutional partners</strong><small>Partner records and verification</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/funding"><span className="admin-section-number">04</span><span className="admin-section-copy"><strong>Funding management</strong><small>Funding opportunities and records</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/content"><span className="admin-section-number">05</span><span className="admin-section-copy"><strong>Website and CMS</strong><small>Editorial drafts and review queue</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/applications"><span className="admin-section-number">06</span><span className="admin-section-copy"><strong>Volunteer applications</strong><small>Review and manage applications</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
          <Link className="admin-section-link" href="/workspace/administration/employment-applications"><span className="admin-section-number">07</span><span className="admin-section-copy"><strong>Employment applications</strong><small>Recruitment and applicant review</small></span><span className="admin-section-arrow" aria-hidden="true">↗</span></Link>
        </nav>
        {organizations.length > 1 && <label className="admin-org-picker">Organisation<select value={organizationId} onChange={(event) => setOrganizationId(event.target.value)}>{organizations.map((org) => <option key={org.id} value={org.id}>{org.name}</option>)}</select></label>}
        {error && <p className="workspace-error" role="alert">{error}</p>}
        {notice && <p className="workspace-notice" role="status">{notice}</p>}
        {accessLoading ? <p className="workspace-muted">Checking organisation permissions…</p> : !membership || !(membership.roles ?? [membership.role]).some((role) => ["admin", "founder", "executive"].includes(role)) ? (
          <section className="staff-card"><h2>Administrator access required</h2><p>Your current organisation role does not permit membership administration. Ask an organisation administrator for access.</p><Link className="secondary-action" href="/workspace">Return to workspace</Link></section>
        ) : (
          <>
            <div className="workspace-stats admin-stats">
              <article><span>MEMBERSHIPS</span><strong>{members.length}</strong><p>Including invitations and suspended accounts</p></article>
              <article><span>ACTIVE MEMBERS</span><strong>{members.filter((item) => item.status === "active").length}</strong><p>Current organisation access</p></article>
              <article><span>PENDING INVITATIONS</span><strong>{members.filter((item) => item.status === "invited").length}</strong><p>Awaiting acceptance</p></article>
            </div>
            <div className="staff-grid admin-grid">
              <section className="staff-card">
                <p className="eyebrow">NEW USER ONBOARDING</p>
                <h2>Invite a person by email</h2>
                <p>Send a one-time, expiring invitation. The recipient verifies control of the mailbox, creates a password and receives only the roles and curriculum scope selected here.</p>
                <form onSubmit={inviteNewPerson}>
                  <label>Email address<input name="email" type="email" autoComplete="email" maxLength={320} required /></label>
                  <fieldset className="membership-role-assignments"><legend>Assigned roles</legend>
                    {(["learner", "employee", "researcher", "youth_volunteer", "institutional_partner", "funder", "programme_manager", "admin", "founder", "executive"] as const).map((role) => <label key={role}><input type="checkbox" name="new_roles" value={role} defaultChecked={false} disabled={["admin", "founder", "executive"].includes(role) && administration?.owner_user_id !== membership?.user_id} />{role.replaceAll("_", " ")}{["admin", "founder", "executive"].includes(role) ? " (owner only)" : ""}</label>)}
                  </fieldset>
                  <p className="workspace-muted">Course, cohort and programme scope currently apply to learner-only invitations. Staff, researcher, partner and funder roles are organisation-scoped until granular programme permissions are implemented.</p>
                  <label>Invitation validity<select name="expires_in_hours" defaultValue="168"><option value="24">24 hours</option><option value="72">3 days</option><option value="168">7 days</option><option value="336">14 days</option><option value="720">30 days</option></select></label>
                  <label>Programme ID (optional)<input name="programme_id" maxLength={36} /></label>
                  <label>Published course ID (optional)<input name="course_id" maxLength={36} /></label>
                  <label>Open cohort ID (optional)<input name="cohort_id" maxLength={36} /></label>
                  <label>Onboarding message<textarea name="message" maxLength={1000} rows={3} /></label>
                  <button className="primary-action" disabled={busyId === "new-invite"}>{busyId === "new-invite" ? "Sending invitation…" : "Send secure invitation"}</button>
                </form>
                {invitationLink && <div className="workspace-notice" role="status"><p>Staging-only invitation link:</p><p><a href={invitationLink}>{invitationLink}</a></p><button className="secondary-action" type="button" onClick={() => void navigator.clipboard.writeText(invitationLink)}>Copy invitation link</button></div>}
                <div className="admin-member-list">
                  {onboardingInvitations.map((item) => <article className="admin-member-row" key={item.id}>
                    <div className="admin-member-meta"><strong>{item.email}</strong><span>{item.roles.join(" · ")} · {item.status} · Expires {new Date(item.expires_at).toLocaleString()}</span></div>
                    <div className="admin-member-actions">
                      {!["accepted", "revoked"].includes(item.status) && <button className="secondary-action" disabled={busyId === item.id} onClick={() => void perform(item.id, "Invitation rotated and resent.", () => apiPost(`/organizations/${organizationId}/onboarding-invitations/${item.id}/resend`, {}))}>Resend / rotate</button>}
                      {!["accepted", "revoked"].includes(item.status) && <button className="secondary-action" disabled={busyId === item.id} onClick={() => void perform(item.id, "Invitation revoked.", () => apiDelete(`/organizations/${organizationId}/onboarding-invitations/${item.id}`))}>Revoke</button>}
                    </div>
                  </article>)}
                </div>
              </section>
              <section className="staff-card">
                <h2>Invite an existing account</h2>
                <p>The person must first create an account from the public sign-in page using this exact email address. Then invite that account and share its private acceptance link. Access remains inactive until the invitee signs in and accepts.</p>
                <form onSubmit={invite}>
                  <label>Account email / identifier<input name="identifier" type="text" inputMode="email" autoComplete="email" maxLength={320} required /></label>
                  <label>Organisation role<select name="role" required><option value="programme_manager">Programme manager</option><option value="employee">Employee</option><option value="founder">Founder (owner only)</option><option value="executive">Executive (owner only)</option><option value="researcher">Researcher</option><option value="youth_volunteer">Youth volunteer</option><option value="institutional_partner">Institutional partner</option><option value="funder">Funder</option><option value="learner">Learner</option></select></label>
                  <button className="primary-action" disabled={busyId === "invite"}>{busyId === "invite" ? "Creating invitation…" : "Create invitation"}</button>
                </form>
                {invitationLink && <div className="workspace-notice" role="status"><p>Private invitation link (share only with the intended recipient):</p><p><a href={invitationLink}>{invitationLink}</a></p><button className="secondary-action" type="button" onClick={() => void navigator.clipboard.writeText(invitationLink)}>Copy invitation link</button></div>}
              </section>
              {administration?.owner_user_id === membership.user_id && <section className="staff-card">
                <h2>Transfer ownership</h2>
                <p>The new owner must already be an active member. Your role becomes programme manager after transfer.</p>
                <form onSubmit={transferOwnership}>
                  <label>New owner user ID<input name="user_id" minLength={1} maxLength={36} required /></label>
                  <button className="secondary-action" disabled={busyId === "ownership"}>Transfer ownership</button>
                </form>
              </section>}
            </div>
            <section className="staff-card admin-member-section">
              <div className="section-heading"><div><p className="eyebrow">ACCESS CONTROL</p><h2>Organisation members</h2></div><span>{members.length} records</span></div>
              <div className="admin-member-list">
                {members.map((item) => (
                  <article className="admin-member-row" key={item.id}>
                    <div className="admin-member-meta"><strong>{item.identifier || item.user_id}</strong><span>{(item.roles ?? [item.role]).map((role) => role.replaceAll("_", " ")).join(" · ")} · {item.status} · Account ID: {item.user_id}</span></div>
                    <div className="admin-member-actions">
                      <label>Role<select aria-label={`Role for ${item.identifier || item.user_id}`} value={item.role} disabled={busyId === item.id || item.status !== "active"} onChange={(event) => void perform(item.id, "Member role updated.", () => apiPatch(`/organizations/${organizationId}/memberships/${item.id}/role`, { role: event.target.value }))}>
                        {administration?.owner_user_id === membership.user_id && <><option value="admin">Administrator</option><option value="founder">Founder</option><option value="executive">Executive</option></>}<option value="employee">Employee</option><option value="programme_manager">Programme manager</option><option value="researcher">Researcher</option><option value="youth_volunteer">Youth volunteer</option><option value="institutional_partner">Institutional partner</option><option value="funder">Funder</option>
                      </select></label>
                      {item.status !== "invited" && <button className="secondary-action" disabled={busyId === item.id || item.role === "admin" && item.status === "active" && members.filter((m) => m.role === "admin" && m.status === "active").length <= 1 || item.user_id === membership.user_id && item.status === "active"} onClick={() => void perform(item.id, item.status === "suspended" ? "Membership reactivated." : "Membership suspended.", () => apiPatch(`/organizations/${organizationId}/memberships/${item.id}/status`, { status: item.status === "suspended" ? "active" : "suspended" }))}>
                        {item.status === "suspended" ? "Reactivate" : "Suspend"}
                      </button>}
                      {item.status === "active" && <form onSubmit={(event) => void updateRoles(event, item)} className="membership-role-assignments">
                        <span>Additional role assignments</span>
                        {(["admin", "founder", "executive", "employee", "programme_manager", "researcher", "youth_volunteer", "institutional_partner", "funder", "learner"] as Membership["role"][]).filter((role) => role !== item.role).map((role) => <label key={role}>
                          <input type="checkbox" name="roles" value={role} defaultChecked={item.roles?.includes(role) ?? false} disabled={["admin", "founder", "executive"].includes(role) && administration?.owner_user_id !== membership.user_id} />
                          {role.replaceAll("_", " ")}
                        </label>)}
                        <button className="secondary-action" type="submit" disabled={busyId === item.id}>Save roles</button>
                      </form>}
                    </div>
                  </article>
                ))}
              </div>
            </section>
            <section className="staff-card admin-audit-section">
              <div className="section-heading"><div><p className="eyebrow">GOVERNANCE HISTORY</p><h2>Audit events</h2></div><span>Latest {events.length}</span></div>
              {events.length === 0 ? <p className="workspace-muted">No governance events have been recorded yet.</p> : events.map((item) => (
                <article className="admin-audit-row" key={item.id}><div><strong>{item.action.replaceAll(".", " ")}</strong><small>{new Date(item.created_at).toLocaleString()}</small></div><p>Actor: {item.actor_user_id}{item.subject_user_id ? ` · Subject: ${item.subject_user_id}` : ""}</p><pre>{JSON.stringify(item.changes, null, 2)}</pre></article>
              ))}
            </section>
          </>
        )}
      </section>
    </main>
  );
}
