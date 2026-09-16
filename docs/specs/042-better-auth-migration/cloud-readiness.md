# Cloud preparation evidence

Date: 2026-09-16. This records completed preparation, not a production authentication cutover.

Latest release authorization: the user now explicitly authorizes commit, push and deployment. See [release.md](release.md) for the compatibility release scope and fresh evidence. Earlier approval limitations below are historical; Better Auth activation prerequisites remain incomplete.

## Latest checkpoint: Neon configuration complete

The user selected Singapore for the dedicated database and frontend functions, keeping the backend in Tokyo. They then requested stopping this checkpoint after Neon configuration and will test real email themselves. No agent-sent real email is authorized. Commit has conditional advance approval after successful user testing; push still awaits confirmation. No Git mutation or deployment has occurred.

- Created `tech-content-auth`, Neon project `late-moon-72616859`, Vercel resource `store_7UaMvCFeQOBQuzcX`, under existing installation `icfg_G9ajPM5bN9iqR7bVz1Dc7Heb`.
- Provisioned with `free_v3`, `region=sin1`, `auth=false`. Fresh inspection: Available, Free, Owned. Neon-managed auth is disabled; the app continues using its approved self-hosted Better Auth implementation.
- Connected only to `tech-content-frontend` production with prefix `AUTH_`. Pooled `AUTH_DATABASE_URL` and direct `AUTH_DATABASE_URL_UNPOOLED` are present in encrypted Vercel settings. Preview/development do not share this connection.
- Confirmed expected Singapore host, encrypted socket, authorized peer certificate and TLSv1.3 with `sslmode=verify-full`. `pg_stat_ssl` reports the provider's internal proxy/database leg, not client TLS.
- Confirmed empty public schema, then passed dry-run, apply and read-back for `001-better-auth.sql`, `002-identity-import.sql`, `003-recovery-journal-cursor.sql`. Post-apply: zero users, zero sessions. No source identities imported.
- Local `frontend/vercel.json` selects `sin1` for a future deployment. Existing deployment region is unchanged.
- Provisioning also automatically added official `neondatabase/agent-skills` files at `.agents/skills/neon/`, `.agents/skills/neon-postgres/` and changed `skills-lock.json`. Retained for review; no suggested ORM/driver package was installed.

[Resource dashboard](https://vercel.com/jacksens-projects/~/stores/integration/store_7UaMvCFeQOBQuzcX).

Production journal initialization, Resend and remaining auth credentials/settings, source export/import, live restore/rollback and platform verification remain pending. Online login is still Supabase, so testing it does not validate the new Better Auth mail flow.

## Existing Supabase source

- Exact project: `tech-content-web`, ref `alkvxizakcnyacgjaxof`, organization `uqsxmrvizibdlogfoqhr`, Tokyo.
- User authorized restoring this same project without payment or user modifications. Dashboard showed the FREE organization and paused project before the one Resume confirmation.
- Observed transition: `INACTIVE` → `COMING_UP` → `RESTORING` → `ACTIVE_HEALTHY` in the existing Supabase CLI. Dashboard also confirmed restoration complete and Healthy.
- No plan, region, password, user or authentication setting was changed. Other projects were untouched.
- The prior read-only Keychain preflight ended successfully with an older inactive/free observation; no API restore was submitted by that helper. It is no longer a pending access blocker.

An aggregate-only SELECT in the project's SQL Editor checked the exact fields used by the source exporter and returned the following at `2026-09-16 07:33:36.557249+00`:

| Check | Result |
|---|---:|
| Users | 2 |
| Verified emails | 2 |
| Unverified emails | 0 |
| Currently banned | 0 |
| Soft-deleted | 0 |
| Anonymous or SSO users | 0 |
| Users with a non-email identity provider | 0 |
| Missing/blank emails | 0 |
| Groups colliding after lowercase/trim normalization | 0 |

No email, UUID, password, token or user metadata was returned by this query. The dashboard created an Untitled query snippet containing only the aggregate SQL. These counts prove a live preliminary inventory, not an encrypted export, identity-by-identity reconciliation, source freeze or final migration delta. Current source accounts may still change.

## Resend and DNS

The user explicitly approved adding the free sender domain and only its required DKIM, SPF and return-path MX records. Approval excluded paid upgrades, real mail and changes to the 13 existing DNS records.

- Resend domain: `auth.jacksen-ng.com`, ID `aeab0f0b-064f-48e9-8c20-18c89eda2419`.
- Region: Tokyo (`ap-northeast-1`); sender: `login@auth.jacksen-ng.com`; return path: `send.auth.jacksen-ng.com`.
- Transactional plan observed: Free, 3,000/month, 100/day; paid overages disabled. Local example cap changed to 100 under the existing configurable-budget rule; no runtime setting or policy code changed.
- Domain created at 07:29 UTC; dashboard reports DNS verified at 07:32 UTC and Domain verified at 07:33 UTC.
- Open/click tracking is not configured. The final Configuration page presents the Enable tracking metrics / Configure prompt with no tracking subdomain, consistent with [Resend's documented disabled default](https://resend.com/docs/dashboard/domains/tracking). Receiving is disabled. No tracking record was added.
- TLS remains the provider's existing Opportunistic setting; it was not changed by this DNS-only scope.

Exactly three records were added in Spaceship's existing default group, each with 30-minute TTL:

| Type | Host relative to jacksen-ng.com | Content | Priority |
|---|---|---|---|
| TXT | `resend._domainkey.auth` | Exact generated public DKIM value shown below | — |
| TXT | `send.auth` | `v=spf1 include:amazonses.com ~all` | — |
| MX | `send.auth` | `feedback-smtp.ap-northeast-1.amazonses.com` | 10 |

Public DKIM value (not a secret):

```text
p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCkDgP5MyLptK2L9omHYswQayBJqQcaw7Z25jkYtw6lz57OAo2Q4eRS38BbNTDz3Q5KbHKVs7nctvGn3eS6GHT93y7ZC1eC/sqkFyAG3sN4gW8CHCybbS2FYR/F5dUmWOnbtFyiyVF8G+iQClUzGVc4+l04RaaXPo6sKaoSf1VGlwIDAQAB
```

Saved DNS count is 16. Direct queries to `launch1.spaceship.net` returned the exact DKIM/SPF values and MX target/priority. Nameservers, root website, existing DKIM/news/other website records and root DMARC were left intact. No automatic DNS-provider delegation was granted.

## Remaining gates

No Resend API key, dedicated Neon target, production configuration or real mail has been created. Required next work includes secure credential setup, dedicated database/region selection, independent recovery journal selection, encrypted source export/final reconciliation, remaining browser/platform checks, real inbox verification, recovery/rollback rehearsal, conditional dependency remediation and separately authorized release/cleanup. T7 and T14 remain partial/pending despite these preparation results.
