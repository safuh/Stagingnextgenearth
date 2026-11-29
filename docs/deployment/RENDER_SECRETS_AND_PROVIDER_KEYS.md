# Render secrets, API keys and provider configuration

**Scope:** NextGen For Earth staging and production deployments.  
**Last reviewed:** 28 November 2026.

This guide identifies where credentials belong, which integrations currently need them, and which values are public configuration rather than secrets. It reflects the current application settings and provider adapters; it does not imply that an integration is live until its end-to-end acceptance check succeeds.

## Where to enter values

For the hosted staging deployment:

1. Open the [Render dashboard](https://dashboard.render.com/).
2. Select the NextGen For Earth workspace.
3. Open the **API web service** `nextgen-api` (service URL: `https://nextgen-api-au53.onrender.com`).
4. Select **Environment**.
5. Add or update the exact variable names in the tables below. Save changes and allow Render to redeploy/restart the API.
6. Verify the service's deploy status and health endpoint: `https://nextgen-api-au53.onrender.com/api/health`.

The **web service** is `nextgen-web` (`https://nextgen-web-upag.onrender.com`). Its environment should contain only the server-side BFF URL and non-secret public tenant configuration. Do not put provider keys or OAuth client secrets on the web service.

For local development, copy `.env.example` to `.env` at the repository root and `web/.env.example` to `web/.env.local`. Both local files are ignored by Git. Never commit either file.

## API service — required and core settings

| Variable | Required / purpose | Where it comes from |
|---|---|---|
| `DATABASE_URL` | Required PostgreSQL connection string. Prefer Render's internal database URL. | Render PostgreSQL resource → Connect → Internal Database URL; adapt scheme only if needed (the app accepts `postgres://` and `postgresql://`). |
| `JWT_SECRET_KEY` | Required, unique high-entropy signing secret, at least 32 characters. | Generate a new random value for each environment; never reuse the local or staging value in production. |
| `ENVIRONMENT` | `production` for hosted services; enables production security validation. | Set explicitly. |
| `DEPLOYMENT_STAGE` | `staging` for the demo deployment; `production` for production. | Set explicitly and do not confuse with `ENVIRONMENT`. |
| `PUBLIC_BASE_URL` | Canonical public web origin, no trailing slash. | Staging: `https://nextgen-web-upag.onrender.com`; production: the verified production domain. |
| `CORS_ORIGINS` | Exact browser origins if cross-origin requests are used. | Use the exact web origin, e.g. `["https://nextgen-web-upag.onrender.com"]`; do not use `*` with credentials. The same-origin BFF should remain the normal browser path. |
| `CORS_ALLOW_CREDENTIALS` | Keep false unless a reviewed cross-origin cookie design requires it. | `false` by default. |

Generate a JWT secret locally (do not paste it into chat):

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the generated value directly into Render's API service Environment page. Never put it in a GitHub issue, commit, Notion page, frontend variable or presentation.

## Identity: email delivery and Google sign-in

These values belong on the **API service only**.

### SMTP (invitations, verification and recovery)

| Variable | Value |
|---|---|
| `SMTP_HOST` | SMTP hostname from your email provider |
| `SMTP_PORT` | Usually `587` for STARTTLS; confirm with provider |
| `SMTP_USERNAME` | Provider SMTP username, if required |
| `SMTP_PASSWORD` | SMTP password/API credential — secret |
| `SMTP_SENDER` | Verified sender, e.g. `NextGen For Earth <accounts@your-verified-domain>` |
| `SMTP_STARTTLS` | `true` |
| `SMTP_TIMEOUT_SECONDS` | Optional; default `15` |

Before enabling: verify the sender domain, configure SPF and DKIM, publish a DMARC policy, and send a test to a mailbox you control. Do not use a personal mailbox's ordinary password; create an app password or provider SMTP credential. Without SMTP, invitation delivery is unavailable even if an invitation record is created.

### Google OAuth 2.0 / OpenID Connect

Create an OAuth client of type **Web application** in Google Cloud Console → APIs & Services → Credentials. Add this exact authorised redirect URI:

```text
https://nextgen-web-upag.onrender.com/api/session/google/callback
```

Set on the **API service**:

| Variable | Value |
|---|---|
| `GOOGLE_OIDC_CLIENT_ID` | Google OAuth client ID |
| `GOOGLE_OIDC_CLIENT_SECRET` | Google OAuth client secret — secret |
| `GOOGLE_OIDC_REDIRECT_URI` | Exact URI above; must match the Google Console entry |

Google sign-in authenticates an existing invited local account; it does not create an organisation membership or grant a role. Test with a controlled, already-invited account. Do not set Google secrets as `NEXT_PUBLIC_*` variables.

## Climate and research provider credentials

| Provider | Current credential requirement | Configuration |
|---|---|---|
| NASA POWER | No API key is required by the current adapter. | No secret to add. |
| CHIRPS v3 | No API key is required by the current adapter. | No secret to add. Respect provider terms, citation and request limits. |
| OpenAlex | Current DOI/OpenAlex-ID lookup uses the public Works endpoint without an API key. | No secret required for the implemented lookup. A key is not currently consumed by this application; do not add a guessed variable. |
| Copernicus CDS / ERA5 | CDS account, accepted dataset terms and API token are required. Optional CDS/NetCDF dependencies must also be present in the deployed API image. | Configure the CDS client credentials on the API service as `CDSAPI_URL` (defaults to `https://cds.climate.copernicus.eu/api`) and `CDSAPI_KEY`. The current production image installs `cdsapi`, `xarray` and `netCDF4`, and the adapter passes the URL/token directly to the CDS client. The key is secret. Perform a bounded test request after accepting the dataset terms before treating ERA5 as operational. Never place the token in a browser or repository. |
| ODK Central | Per-organisation Central URL, username and password are entered through the authenticated ODK connection screen; password is encrypted at rest. | API service: `ODK_ENCRYPTION_KEY` and `ODK_TLS_VERIFY=true`. Generate a Fernet key with the command below. Configure a dedicated non-production Central account in the portal, not as a shared global API key. |

Generate the ODK encryption key locally:

```bash
uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

The encryption key must remain stable while encrypted ODK credentials exist. Back it up in your secret manager. Rotating it requires a planned re-encryption/migration of stored credentials; do not replace it casually.

For Copernicus, accept the ERA5 dataset terms in the CDS web interface first. Keep the current ERA5 request bounds (maximum seven days per ingestion request in this provider path) and test with a small point/time window. A credential being configured does not mean a provider request has succeeded.

## Private research file storage and malware scanning

If private dataset uploads are required, configure an S3-compatible object store on the **API service**:

- `OBJECT_STORAGE_ENABLED=true`
- `OBJECT_STORAGE_BUCKET`
- `OBJECT_STORAGE_REGION`
- `OBJECT_STORAGE_ENDPOINT_URL` (optional for AWS; required for many S3-compatible vendors)
- `OBJECT_STORAGE_ACCESS_KEY_ID` — secret
- `OBJECT_STORAGE_SECRET_ACCESS_KEY` — secret

Use a dedicated least-privilege bucket credential, private bucket policy and lifecycle/backup policy. Do not use a personal cloud account's root key. Leave object storage disabled until bucket access, upload, quarantine and download-grant flows have been tested.

Malware scanning additionally requires `MALWARE_SCANNING_ENABLED=true`, a reachable private `CLAMAV_HOST`, and a running ClamAV service. Do not enable scanning without the scanner; files must remain quarantined until a clean scan result exists.

## Web service configuration (not secret)

On the **web service only**:

| Variable | Purpose |
|---|---|
| `BACKEND_API_HOSTPORT` | Render Blueprint web-to-API internal host:port reference, supplied from the `nextgen-api` service. Keep the Blueprint-managed value. |
| `BACKEND_API_URL` | Local development fallback in `web/.env.local`, e.g. `http://127.0.0.1:8000/api`. It is not the Render Blueprint variable. Do not prefix with `NEXT_PUBLIC_`. |
| `NEXT_PUBLIC_ORGANIZATION_SLUG` | Public organisation slug, currently `next-gen-for-earth-demo` for staging. This is not a secret. |
| `ACCESS_TOKEN_MINUTES` | Must match API value; currently `15`. |
| `REFRESH_TOKEN_DAYS` | Must match API value; currently `14`. |

The web BFF handles browser sessions using HttpOnly cookies. Never expose API tokens, database URLs, SMTP credentials, OAuth client secrets, object-storage keys or ODK encryption keys in client-side variables.

## Staging-only demonstration flags

These belong on the **dedicated staging API service only**:

- `DEPLOYMENT_STAGE=staging`
- `CLIMATE_DEMO_SEED_ENABLED=true` only while the synthetic public climate showcase is intentionally required.
- `LEARNING_DEMO_SEED_ENABLED=true` only for the synthetic learner demonstration fixtures, if the staging seed path is being used.
- `CLIMATE_INGESTION_QUEUE_ENABLED=false` until a dedicated Render Background Worker has been provisioned, configured and accepted.
- `IDENTITY_MANUAL_INVITATION_LINKS_ENABLED=true` is currently enabled by the staging Blueprint only. It lets authorised administrators copy an invitation link when SMTP delivery is unavailable; keep it disabled in production.
- Keep `ENVIRONMENT=production` on hosted staging when production security behaviour is desired; it is independent from `DEPLOYMENT_STAGE`.

Never copy these staging demo flags into production. Production deployment stage blocks synthetic climate publication.

## Do not create or configure these as frontend secrets

- `NEXT_PUBLIC_GOOGLE_CLIENT_SECRET`
- `NEXT_PUBLIC_SMTP_PASSWORD`
- `NEXT_PUBLIC_DATABASE_URL`
- `NEXT_PUBLIC_JWT_SECRET_KEY`
- `NEXT_PUBLIC_CDSAPI_KEY`
- Any `NEXT_PUBLIC_*` variable containing a credential, token or private URL.

If a key has ever been committed, pasted into an issue/chat, or shipped to a browser bundle, rotate it at the provider immediately and redeploy.

## Safe setup order

1. Confirm the Render API and web services are attached to the intended staging branch and the API health endpoint is healthy.
2. Confirm the API uses the intended Render PostgreSQL **internal** URL and that migrations have been applied.
3. Set/verify `JWT_SECRET_KEY`, `PUBLIC_BASE_URL`, `ENVIRONMENT` and `DEPLOYMENT_STAGE`.
4. If SMTP is not available, keep it unconfigured and use the staging-only manual invitation-link workflow.
5. Configure Google OAuth, then test the exact callback with an already-invited controlled account.
6. Configure ODK encryption and a non-production Central account; verify connection and form discovery.
7. Configure object storage and scanner only when the storage workflow is ready for acceptance.
8. Configure Copernicus only after CDS terms and a bounded test request are ready.
9. Test NASA POWER/CHIRPS provider calls separately; no API key should be invented for these adapters.
10. Recheck the public website, learner sign-in, account security, invitation acceptance and research/climate workspace in a real browser.

## Secret handling checklist

- [ ] Secrets are entered directly into Render Environment or a managed secret store.
- [ ] No secrets are in Git, Notion, tickets, screenshots, presentation slides or browser variables.
- [ ] Staging and production have different JWT, SMTP, OAuth, ODK and storage credentials.
- [ ] Provider credentials use least privilege and are revocable.
- [ ] Access to Render Environment settings is restricted to operators who need it.
- [ ] Rotations are planned, documented and tested.
- [ ] Logs and API error responses never include raw credentials, tokens or passwords.
