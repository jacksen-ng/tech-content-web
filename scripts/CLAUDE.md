# scripts/

Operational shell scripts. They follow the project rule: **tooling runs in Docker / managed services, never via host pip installs.**

## Files

| File | What it does |
|---|---|
| `analyze.sh` | Runs the content analyzer end-to-end **inside Docker** (builds the backend image, runs `python -m pipelines.rebuild_knowledge`, bind-mounts `./reports/`). Reads the corpus from Cloudflare R2 over the S3 API. Output: `reports/<jst-date>/report.md` + `features.json`. Needs Docker and a root `.env` carrying `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` (hard requirement — the script exits if any is missing) plus optionally `GEMINI_API_KEY` (without it the narrator sections are empty). |

## Rules
These touch real cloud resources and credentials. Any run that deploys, mutates cloud state, or handles a key requires **explicit user approval per-action** (route through harness-engineering Phase 7). Never echo a full secret — mask all but the last 4 chars.

## Full picture (skill)
`tcw-cloud-infra` — Vercel layout, R2 / Upstash, cron, secrets discipline.
