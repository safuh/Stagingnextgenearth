# Partner and funder management operations

**Milestone:** M174
**Scope:** verified partner identity, external portal access, funder reporting, due diligence and agreement lifecycle.

## Identity and onboarding

External representatives are not granted organisation-wide access merely because they hold an institutional_partner or funder membership role.

1. Create the institutional partner or funder record under the correct organisation.
2. Complete partner verification and set the relationship to active.
3. Add a named contact with a verified email address.
4. Record the representative's contact permission. The admin UI makes this an explicit attestation.
5. Invite that exact email with the matching role and partner_id.
6. The representative accepts the one-time invitation. Existing accounts must prove control of their existing password; new accounts create a password.
7. Acceptance creates a partner_membership_access grant scoped to that partner record.

Funder invitations require a partner record with partner_type=funder; institutional-partner invitations require a non-funder partner type. An invitation is rejected if the contact is inactive, contact permission is absent/withdrawn, the partner is unverified/inactive, or the role does not match the record.

An administrator can also grant a verified partner record to an existing active membership through:

- POST /api/organizations/{organization_id}/partners/{partner_id}/memberships
- GET /api/organizations/{organization_id}/partners/{partner_id}/memberships
- DELETE /api/organizations/{organization_id}/partners/{partner_id}/memberships/{access_id}

Grants are organisation-scoped, unique per membership/partner pair, audited, and revocable. A revoked grant immediately removes that partner's portal data.

## Partner portal data boundary

Partner and funder users see only partner records explicitly linked to their membership. The portal filters programme listings by active/planned programme_partners links. Programme reporting returns 404 for programmes that are not linked to the caller's partner record.

The shared access resolver also blocks partner access when the latest review for any review type is pending, failed or remediation_required, or when a passed review has passed its next_review_at date. Starting a re-review therefore does not temporarily restore access after a failed check. Administrators must record a fresh passing review before access resumes.

## Due diligence

Administrators can create and update reviews for:

- legal registration
- sanctions screening
- safeguarding
- data protection
- financial controls
- references
- other

Statuses are pending, passed, failed, and remediation_required. Findings, reviewer identity, review time, next review time and a private evidence reference are retained. Evidence references must be private storage keys; public URLs and filesystem paths are rejected. Due-diligence records are internal and are not exposed in the external partner portal.

## Agreement lifecycle

Agreement types include MoU, grant, service, data-sharing and research-collaboration agreements. Records include a unique organisation reference, scope, currency/value, effective dates and a private document-storage reference.

Allowed transitions:

draft -> review -> approved -> signed -> active -> expired or terminated

A review may return to draft. Signing requires a private signed-document reference, which is attached atomically with the signature transition after approval. Activation requires a signed agreement and cannot occur before its effective date. Expiry cannot be recorded before the end date. Approved/signed/active agreement terms are immutable through the ordinary update route. Changes should be captured in a new agreement/version rather than silently rewriting a signed instrument.

External partner representatives see only approved or later-stage agreement metadata belonging to their linked partner record. Private document references and internal due-diligence evidence are not exposed.

## Funder reporting

GET /api/organizations/{organization_id}/funding/partner-report returns only non-draft awards linked to the authenticated funder's partner record.

Each award is reported separately in its own currency and includes:

- award amount and status
- pledge, commitment and expenditure ledger totals
- budgeted and unallocated amounts
- budget-line budget, expenditure and remaining amounts
- programme deliverables attached to award budget lines, including due dates and status

Pledges, commitments and expenditure are distinct accounting categories. A commitment is not a cash disbursement. Values are never aggregated across currencies. Internal evidence URLs, learner-level records and private reviewer notes are not exposed.

Programme deliverables continue to use the programme delivery workflow and its submission/review audit trail. Funder reporting is read-only.

The partner portal provides bounded CSV exports for its authorised programme reports and funder portfolio. Exports call the same server-side access and disclosure rules as the JSON views, include only linked programmes/awards, suppress below-threshold cohorts, escape spreadsheet formula prefixes, and return private/no-store responses. Internal funding reports remain administrator-only.

## Deployment and verification

- Apply Alembic revisions 0072_partner_membership_access and 0073_partner_governance.
- Verify migration upgrade/downgrade/re-upgrade against PostgreSQL/PostGIS before release.
- Keep SMTP and Google OAuth secrets in Render's secure environment settings.
- IDENTITY_MANUAL_INVITATION_LINKS_ENABLED=true is allowed only on the staging deployment. It exposes one-time invitation links to authorised administrators when SMTP is not configured; do not enable it in production.
- Do not upload signed agreements or due-diligence documents to public URLs. The current API stores private object-storage references; the secure file-upload and retention policy must be configured before accepting actual legal evidence.
