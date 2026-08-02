# Migration Proposal: GCP (Cloud Run) to Oracle Cloud Infrastructure (Always Free)

Status: SUPERSEDED as the chosen path (2026-08-02) by `docs/specs/035-vercel-migration/`
(full-Vercel migration). Retained as the documented contingency — fallback plan B (Vercel
frontend + OCI backend VM) per that spec's `fallback.md`.

Author: migration research pass. Date: 2026-07-19.

---

## 1. Motivation

The GCP free coupon funding this project is expiring. We need a target platform with a
**permanent** free tier (not a time-boxed trial) that can host an always-on FastAPI + SSE
backend, a Next.js frontend, and a daily crawler at zero cost. Oracle Cloud Infrastructure
(OCI) "Always Free" is the strongest fit because it grants a genuinely persistent ARM VM plus
object storage, rather than a 12-month credit that then bills.

North star is unchanged: "the advisor opens the URL and gets it within 30 seconds." An
always-on VM actually serves that better than Cloud Run — no cold start.

## 2. Executive summary (recommendation)

Run the whole stack on **one OCI Ampere A1 Compute VM** with **Docker Compose**, fronted by
**Caddy** for automatic HTTPS, with the crawler as a host **cron** job. This mirrors the
existing `docker-compose.yml` almost verbatim, so the conceptual migration cost is low.

The critical finding from the current-state audit: **the only application-code coupling to a
GCP managed service is one file, `backend/core/gcs.py`.** Everything else (LLM providers,
config, logging, sessions) is already cloud-portable. The migration is therefore "swap one
storage implementation + rewrite the deploy/ops layer," not an application rewrite.

Recommended decisions (detailed in section 7):
- **Storage seam:** OCI Object Storage via the S3-compatible API (durable independent of the
  VM; keeps the current architecture). Local block-volume directory is a valid simpler
  alternative if paired with a PAYG account.
- **Account type:** upgrade to Pay-As-You-Go (PAYG). It keeps the same free allowances but
  removes the two biggest free-tier risks (out-of-capacity when provisioning A1, and idle
  instance reclamation). A budget alert guards against accidental charges.
- **TLS/domain:** Caddy auto-HTTPS behind a real domain (single origin, path-routed).

Rough effort: **M** (a few focused sessions). The long pole is provisioning the A1 VM (OCI
capacity availability) and re-wiring CI, not code.

## 3. Current-state analysis (what actually binds us to GCP)

Audited from the live repo: three deploy workflows, both Dockerfiles, `docker-compose.yml`,
`core/gcs.py`, `core/config.py`, `core/logging.py`, `requirements.txt`, and a grep of all GCP
SDK usage.

| Layer | Current GCP usage | Portability | Code change |
|---|---|---|---|
| LLM / external APIs | OpenAI, Anthropic, Gemini, Serper (all API keys) | Cloud-agnostic | None |
| Object storage | GCS via `core/gcs.py` (`google-cloud-storage`) | **Only real code seam** | Rewrite 1 file |
| Config / secrets | `core/config.py` reads `os.environ` only (pydantic-settings) | Portable (env vars) | None |
| Logging | `core/logging.py` writes to stdout; no Cloud Logging | Portable (Docker captures stdout) | None |
| Compute (backend) | Cloud Run Service `tech-content-backend` (min=1, 1Gi, `$PORT`) | Container runs anywhere | Deploy only |
| Compute (frontend) | Cloud Run Service `tech-content-frontend` (Next.js standalone) | Container runs anywhere | Deploy only |
| Scheduled crawler | Cloud Run Job `crawler` + Cloud Scheduler (`0 23 * * *` UTC) | Entry is `python -m pipelines.crawl_all` | Deploy only (VM cron) |
| Image registry | Artifact Registry | Swap to GHCR or OCIR | CI only |
| Secrets store | Secret Manager + Actions secrets (env-injected) | Env file (chmod 600) or OCI Vault | Deploy only |
| CI | GitHub Actions (`gcloud` + SA key `GCP_SA_KEY`) | Keep Actions; change deploy step | Workflow edit |
| Database | None (GCS files + in-memory sessions) | — | None |

Files that touch GCS (all through the `core/gcs.py` wrapper): `scraper/storage.py`,
`scraper/sources/base.py`, `scraper/sources/anthropic.py`, `library/index.py`,
`analyzer/storage.py`. They call `gcs.upload_json`, `gcs.exists`, `gcs.list_slugs`,
`gcs.get_bucket()`. Preserving this function surface means callers do not change.

Second scheduled entry to account for: `backend/pipelines/rebuild_knowledge.py` (knowledge
reports). Confirm whether it currently runs on a schedule; if so it becomes a second cron
entry.

## 4. OCI Always Free reality (verified July 2026)

| Resource | Free allowance | Enough for this app? |
|---|---|---|
| Ampere A1 Compute | **2 OCPU / 12 GB** (cut from 4/24 on 2026-06-15 for free-only accounts) | Yes (backend uses 1Gi/1CPU, frontend 512Mi) |
| AMD micro VMs x2 | 1/8 OCPU + 1 GB each | Too small for the real workload |
| Block Volume | 200 GB total + 5 backups | Yes |
| Object Storage | 20 GB (S3-compatible API) | Yes (text corpus) |
| Egress | 10 TB / month | Yes (far more than a demo needs) |
| Flexible Load Balancer | 1 @ 10 Mbps | Not needed (Caddy handles TLS/routing) |
| Autonomous DB | 2 instances x 20 GB | Not needed in v1 (no DB) |

Three gotchas that shape the design:
1. **A1 out-of-capacity.** In popular home regions, provisioning a free A1 instance often
   fails with "out of host capacity," sometimes for days. Mitigation: pick a less-congested
   home region and/or upgrade to PAYG (higher provisioning priority).
2. **Idle reclamation.** Free instances with 95th-percentile CPU < 20% over 7 days may be
   reclaimed. An always-on backend is usually safe, but a low-traffic demo is at some risk.
   PAYG instances are exempt.
3. **Silent limit cuts.** Oracle changed the A1 allowance in June 2026 with no announcement.
   Treat the free tier as subject to change; do not build anything that breaks if the box
   must be resized to 2 OCPU / 12 GB.

## 5. Product mapping (GCP / AWS to OCI) and why a VM, not a Cloud Run clone

| Category | GCP | AWS | OCI | Always Free? |
|---|---|---|---|---|
| VM / IaaS | Compute Engine | EC2 | Compute Instances (A1 / AMD) | Yes (2 OCPU/12GB A1) |
| Serverless container | Cloud Run | Fargate / App Runner | Container Instances | Consumes the A1 free budget, metered by runtime |
| Managed Kubernetes | GKE | EKS | OKE | Control plane free; workers on free A1 |
| Serverless functions | Cloud Functions | Lambda | OCI Functions | Yes (2M invocations/month) |
| Image registry | Artifact Registry | ECR | OCIR | Yes (counts against object storage) |
| Object storage | GCS | S3 | Object Storage | Yes (20 GB) |
| Block storage | Persistent Disk | EBS | Block Volumes | Yes (200 GB) |
| Load balancer | Cloud Load Balancing | ELB / ALB | Flexible Load Balancer | Yes (1 @ 10 Mbps) |
| API gateway | API Gateway | API Gateway | API Gateway | No (paid, ~$3/M) |
| Secrets | Secret Manager | Secrets Manager | Vault / Secrets | Yes (limited free) |
| Scheduled jobs | Cloud Scheduler | EventBridge Scheduler | No clean equivalent (Resource Scheduler / Functions+Events / VM cron) | — |
| Relational DB | Cloud SQL | RDS | Autonomous DB / MySQL / PostgreSQL | Yes (2x20 GB) |

The literal Cloud Run analog is **Container Instances** (serverless single container, like
Fargate). We still choose a plain Compute VM because:
- **Fixed reservation vs metered consumption.** A VM is a fixed 2 OCPU/12 GB reservation;
  Container Instances / Functions bill by runtime and are easier to overrun on a free-only
  account.
- **No free scale-to-zero HTTP service.** Cloud Run's savings come from scaling to zero at
  zero cost; OCI Always Free has no equivalent. Since the demo needs an always-warm endpoint
  (min-instances=1), an always-on VM is the direct form and removes cold starts.
- **Lowest conceptual delta.** The repo already has `docker-compose.yml`; a VM reuses it.
  Container Instances would require OCIR images plus a paid API Gateway for HTTPS/routing.
- **Crawler scheduling.** OCI has no clean Cloud Scheduler analog; a one-line VM `cron` is the
  simplest replacement.

Use Container Instances / OKE / Functions only if we later want per-service serverless (PAYG),
K8s practice, or event-triggered micro-logic respectively. None fits an always-on SSE backend.

## 6. Target architecture

```
Internet
   |
   v  (443, auto-HTTPS)
+----------------------------------------------------+
|  OCI Ampere A1 VM  (Ubuntu 22.04, 2 OCPU / 12 GB)  |
|                                                    |
|  Caddy  (reverse proxy + automatic TLS)            |
|    app.example.com/       ->  frontend :3000       |
|    app.example.com/api/*  ->  backend  :8080       |
|                                                    |
|  docker compose:                                   |
|    - frontend  (Next.js standalone, node server.js)|
|    - backend   (uvicorn api.main:app)              |
|                                                    |
|  cron (daily 23:00 UTC):                           |
|    docker compose run --rm crawler                 |
|      (python -m pipelines.crawl_all)               |
|                                                    |
|  storage: OCI Object Storage (S3 API)   [D1]       |
|  secrets: /opt/tcw/.env (chmod 600)                |
+----------------------------------------------------+
```

Notes:
- **Single origin removes the CORS pain.** Today the backend must allow-list two Cloud Run
  URL aliases. Behind one domain with path routing, frontend and backend are same-origin;
  the CORS allow-list shrinks to that one domain (plus localhost for dev).
- **`NEXT_PUBLIC_API_URL`** becomes the stable public domain, baked at frontend build time. No
  more `gcloud run services describe` hash-URL lookup.
- **Health check.** Caddy (or an external uptime ping) hits `/health`, which also keeps the
  box above the idle-reclamation threshold on a free account.

## 7. Key decisions (recommendations, to confirm before the spec gate)

### D1 - Storage seam (`core/gcs.py`)
- **Recommended: OCI Object Storage (S3-compatible).** Replace `google-cloud-storage` with
  `boto3` behind the same `core/gcs.py` function surface. Data survives VM loss/reclamation,
  keeps the current object-store architecture, and stays portable to any future cloud (a
  thesis-defensible property). Only marginally more setup than local disk (bucket + access
  keys). 20 GB free is ample for a text corpus.
- Alternative: **local block-volume directory** (`/data/raw-blogs/...`). Simplest, zero
  external deps, but data is tied to the VM lifecycle. Acceptable only if paired with PAYG
  (no reclamation) and accepting that a lost VM means re-crawling. The corpus is regenerable,
  so this is not catastrophic, just operationally weaker.
- Not recommended: **keep GCS**. Zero code change but still depends on GCP billing; the whole
  point is to leave GCP before the coupon lapses. Only viable as a temporary bridge.

Either coded option lives entirely behind `core/gcs.py`, so switching later is cheap.

### D2 - Account type
- **Recommended: Pay-As-You-Go (PAYG).** Same free allowances, but exempt from idle
  reclamation and with higher A1 provisioning priority (dodges the out-of-capacity wall).
  Guard with an OCI Budgets alert at a low threshold and never provision non-free shapes. Best
  fit for a demo that must be reliably up for the advisor.
- Alternative: **free-only account** (no card). Zero chance of charges, but exposed to
  out-of-capacity on provisioning and idle reclamation. Fine if we accept occasional
  unavailability and are willing to retry provisioning.

### D3 - Domain and TLS
- **Recommended: Caddy auto-HTTPS behind a real domain** (a cheap .com, or free dynamic DNS
  such as DuckDNS). Single origin, valid certificate, professional-looking URL.
- Not recommended: raw public IP + self-signed cert. Browser warnings undermine the
  "advisor opens the URL and gets it in 30 seconds" goal.

## 8. Migration plan (phased, each phase independently verifiable)

| Phase | Goal | Key steps | Acceptance |
|---|---|---|---|
| 0. Account + network | OCI ready | Create tenancy, pick home region, (D2) upgrade to PAYG, set Budgets alert, create VCN + subnet + security list (allow 80/443/22) | `oci` CLI authenticated; VCN reachable |
| 1. Storage seam | Decouple from GCS | Implement (D1) in `core/gcs.py`; validate read/write locally via `docker compose` against the new backend | Crawl writes and library reads work with GCS unplugged |
| 2. VM up | Stack runs on OCI | Provision A1 VM; install Docker + Compose + Caddy; copy `.env`; `docker compose up -d` | `/health` 200; homepage, `/research`, `/workspace` SSE all work over HTTPS |
| 3. Crawler | Daily data refresh | Add cron entry running the crawler container; wire `rebuild_knowledge` if scheduled | Manual run writes corpus; cron fires at 23:00 UTC |
| 4. CI re-wire | Push-to-deploy again | Change GitHub Actions: build image -> push GHCR/OCIR -> SSH to VM -> `docker compose pull && up -d`; add SSH key secret; retire `GCP_SA_KEY` path | A commit to `backend/**` redeploys the VM automatically |
| 5. Cutover + teardown | Leave GCP | Point domain at the VM; update CORS allow-list; verify end-to-end; only then delete GCP resources (explicit approval) | Public URL served from OCI; GCP resources removed |

Effort is roughly S/M/S/S/M/S. Phase 2 depends on A1 capacity being available at provision
time (the main external unknown).

## 9. Repository change list (precise)

- `backend/core/gcs.py` - rewrite behind the same function names (D1).
- `backend/requirements.txt` - swap `google-cloud-storage` for `boto3` (if D1 = Object
  Storage); drop it entirely (if D1 = local dir).
- `backend/api/main.py` - replace the two Cloud Run aliases in `allow_origins` with the new
  domain (keep localhost).
- `docker-compose.yml` - add a `crawler` service (command `python -m pipelines.crawl_all`) and
  a Caddy service; point storage env at the new backend.
- `Caddyfile` (new) - reverse proxy + auto-HTTPS.
- `.github/workflows/deploy-*.yml` - replace `gcloud` deploy steps with image push + SSH
  deploy; the `paths:` filters can stay.
- `scripts/` - add an OCI bootstrap script; retire `bootstrap-gcp.sh` after cutover.
- `docs/deployment-gcp.md` - superseded by a new `deployment-oci.md`; keep until cutover.
- Remove committed key material from the working tree (`gh-deployer-key.json`,
  `gemini`/`serper` handling) once GCP is gone. Note: `gh-deployer-key.json` should never have
  been in the tree; confirm it is gitignored and rotate the key on cutover.
- No frontend code changes beyond the build-time `NEXT_PUBLIC_API_URL` value.

## 10. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| A1 out-of-capacity at provision | Cannot create the VM | PAYG priority; try alternate home region; retry script |
| Idle reclamation (free account) | VM deleted, demo down | PAYG (exempt) or a health ping to stay > 20% p95 is not reliable — prefer PAYG |
| Single VM = single point of failure | Full outage if VM dies | Data on Object Storage (survives VM); image in registry; re-provision from bootstrap script |
| Silent free-tier cuts | Forced resize | Stay within 2 OCPU / 12 GB by design |
| Accidental paid resource (PAYG) | Unexpected charge | Budgets alert at low threshold; only provision Always-Free shapes |
| TLS cert / renewal | HTTPS breaks | Caddy auto-renews; monitor |
| Secret handling on VM | Key leak | `.env` chmod 600, non-root; rotate keys on cutover; never commit |

## 11. Rollback

The migration is non-destructive until Phase 5. GCP stays fully live through Phases 0-4, so at
any point we can abandon and keep serving from Cloud Run. Cutover is DNS-last: switch the
domain to OCI only after end-to-end verification, and delete GCP resources only after a
stable observation window (and explicit approval). If OCI fails post-cutover, repoint DNS back
to Cloud Run.

## 12. Cost

Target: **$0/month** within Always Free. Items that could incur charges (all avoidable):
egress beyond 10 TB (not remotely reachable for a demo), object storage beyond 20 GB, any
non-free compute shape, API Gateway (not used), Autonomous DB beyond the 2 free instances (not
used). A PAYG Budgets alert makes any drift visible immediately.

## 13. Approvals needed before implementation

1. Confirm D1 (storage seam), D2 (account type), D3 (domain/TLS).
2. Confirm whether `rebuild_knowledge` runs on a schedule (second cron entry).
3. Approve proceeding to the spec gate: `docs/specs/<NNN>-oci-migration/` (requirement /
   design / implementation / testing / fallback). Per project rules, no implementation starts
   before that doc set is written and approved, and every git/delete/deploy action is
   approved per-action.

## 14. Next step

On approval of section 13, write the five-doc spec set and begin at Phase 0. Nothing in this
proposal has been executed; it is analysis and a recommended path only.
