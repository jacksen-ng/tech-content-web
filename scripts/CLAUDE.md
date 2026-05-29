# scripts/

Operational shell scripts. Both follow the project rule: **tooling runs in Docker / managed services, never via host pip installs.**

## Files

| File | What it does |
|---|---|
| `analyze.sh` | Runs the content analyzer end-to-end **inside Docker** (builds the backend image, runs `python -m pipelines.rebuild_knowledge`, mounts host gcloud ADC for GCS + bind-mounts `./reports/`). Output: `reports/<jst-date>/report.md` + `features.json`. Needs Docker, `gcloud auth application-default login`, and a root `.env` with `GEMINI_API_KEY`. |
| `bootstrap-gcp.sh` | **One-time, idempotent** GCP bootstrap (buckets, Artifact Registry, Cloud Run, Scheduler, secrets, SA key for GitHub Actions). Re-running skips existing resources. |

## Rules
These touch real cloud resources and credentials. Any run that deploys, mutates GCP, or handles a key requires **explicit user approval per-action** (route through harness-engineering Phase 7). Never echo a full secret — mask all but the last 4 chars.

## Full picture (skill)
`tcw-cloud-infra` — GCP layout, deploy workflows, secrets discipline.
