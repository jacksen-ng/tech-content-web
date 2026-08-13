# Test results — GCP residue removal

- **Spec:** 036-gcp-residue-removal
- **Run date:** 2026-08-11
- **Environment:** Docker image `tcw-036:final` built from `backend/`, run with `--env-file .env` against **live** Cloudflare R2 (read-only operations only). Host Docker Desktop was not running at the start of Phase 6 and was started before the first build.

Per L-006, a row is PASS/FAIL only after its stated method actually executed. Rows never run are PENDING with an owner.

## Slice 1 — Delete the four dead GCP-only files

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| All four paths gone | `test -e` loop over the four paths (+ `core/gcs.py`) | **PASS** | loop printed nothing; each `rm` was followed by an individual existence check that reported "verified gone" |
| No live references to deleted paths | `grep -rn` for `bootstrap-gcp\|copy_gcs_to_r2\|deployment-gcp\|gh-deployer-key`, excluding `docs/specs/` | **PASS** (after slice 5) | first run surfaced 8 live files, all of which slice 5 then corrected; `.gitignore:24` retains the `gh-deployer-key.json` ignore entry deliberately (a guard, not a reference) |

## Slice 2 — Drop the orphaned dependency and settings

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Image builds without `google-cloud-storage` | `docker build -t tcw-036:test ./backend` | **PASS** | image `sha256:70dd0a87…` written; no import of `google.cloud` survives, or the build's dependency install would not satisfy it |
| App imports cleanly | `docker run … python -c "import api.main"` | **PASS** | printed `app import OK` |
| Removed names absent from backend source | `grep -rn "GCP_PROJECT_ID\|GCP_REGION\|GCS_BUCKET\|google.cloud" backend` | **PASS** | no output |

## Slice 3 — Rewire the local tooling off gcloud ADC

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| No gcloud/ADC reference remains | `grep -n "gcloud\|application_default\|GOOGLE_APPLICATION_CREDENTIALS" scripts/analyze.sh docker-compose.yml` | **PASS** | no output |
| Container with only `--env-file .env` reaches R2 | `docker run … python -c "…object_store.list_keys('raw-blogs/')"` | **PASS** | 630 keys (≥ 627 baseline observed 2026-08-11; the delta matches the 08-10 crawl's `saved: 3`) |
| `docker compose config` parses | `docker compose config --quiet` | **PASS** | printed `compose OK` |
| `analyze.sh` syntax | `bash -n scripts/analyze.sh` | **PASS** | printed `analyze.sh syntax OK` |

`scripts/analyze.sh` was **not executed end-to-end** — testing.md does not require it (a full analyzer run rebuilds reports). Its two failure modes are covered above: the credential path is exercised by the container-reaches-R2 criterion, and the script's own logic by `bash -n`. A real run remains unexercised; owner: user, at next analyzer run.

## Slice 4 — Rename `core/gcs.py` → `core/object_store.py`

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Old module gone, new present | `test -e` both paths | **PASS** | `core/gcs.py` absent, `core/object_store.py` present |
| **`gcs`/`gcp` appear nowhere in backend source** | `grep -rniE "\bgcs\b\|\bgcp\b" backend --include="*.py"` | **PASS** (after correction) | **zero output.** The first version of this check was case-**sensitive** (`grep -rn "gcs"`) and reported clean while eleven uppercase `GCS` docstring references survived in `scraper/runner.py`, `scraper/sources/base.py`, `library/index.py`, `api/routes/library.py`, `pipelines/rebuild_knowledge.py`, and `analyzer/storage.py`. Caught by the final repo-wide sweep, which used `-i`. All eleven corrected; the criterion in `testing.md` now mandates `-i` |
| All six importers load | `docker run … python -c "import api.main, scraper.runner, scraper.storage, scraper.sources.anthropic, scraper.sources.base, library.index, analyzer.storage"` | **PASS** | printed `all importers OK` |
| Call sites inside function bodies execute | `docker run … list_slugs(s.name)` for every class in `SOURCES` | **PASS** | six lines: anthropic 142, claude-docs 189, openai-codex 175, openai-blog 8, google-developers 66, google-opensource 46. Covers all four call sites — `anthropic.py:43` (custom class), `base.py:127` (RSSSource → google-developers), `base.py:253` (LlmsTxtSource → claude-docs, openai-codex), `base.py:360` (SitemapSource → openai-blog, google-opensource) |
| Shared write path resolves | `inspect.getsource(save_post)` asserted free of `gcs` | **PASS** | printed `save_post clean` |
| Object store round-trips against live R2 | `list_keys` / `exists` / `download_text` / `raw_blog_key` | **PASS** | 630 keys; `exists` → True; heartbeat 119 bytes; `raw_blog_key` → `raw-blogs/anthropic/2026-08-11/demo.json` |
| Cron chain imports | `from api.routes.cron import cron_crawl; from scraper.runner import run_all` | **PASS** | printed `cron chain imports OK` |
| `git status` lists the new module (L-005) | `git status --short backend/core/` | **PASS** | `?? backend/core/object_store.py` alongside `D backend/core/gcs.py` — visible to git, not swallowed by an ignore pattern |
| `PostRecord.object_key` runtime path | `LibraryIndex.post_detail()` against live R2 | **PASS** | index loaded 335 records for publisher `anthropic`; `record.object_key` = `raw-blogs/claude-docs/2026-08-11/whats-new-2026-w30.json`; `post_detail` returned "Week 30 · July 20–24, 2026" with 7164 body chars. This is the only code path that reads the renamed field |

Every check above was re-run after `core/gcs.py` was deleted, against a rebuilt image, so none of them passed on a stale copy of the old module.

## Slice 5 — Correct the always-on context documents

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| No live context doc claims a GCP deployment | `grep -rn "Cloud Run\|Secret Manager\|Artifact Registry\|Cloud Scheduler\|GCS"` over the six CLAUDE/AGENTS files and all `.claude/skills/*/SKILL.md` | **PASS** | 3 hits, each read and justified as an explicitly-superseded record, which the criterion allows: `CLAUDE.md:112` and `AGENTS.md:111` ("spec 035 — it superseded the earlier Cloud Run deploy…"), and `tcw-cloud-infra/SKILL.md:39` ("replacing the old Cloud Run Job + Cloud Scheduler pair") |
| Routing tables point at surfaces that exist | read the `tcw-cloud-infra` rows; `find .github -type f \| wc -l` | **PASS** | `.github` holds 0 files; the only remaining mention asserts its *absence* ("There is no `.github/workflows/`"), it is not cited as an anchor |
| `tcw-cloud-infra` ground-truth anchors resolve | `test -e` on all eight anchors | **PASS** | all eight OK: `backend/vercel.json`, `backend/main.py`, `backend/api/main.py`, `backend/core/object_store.py`, `backend/chat/session_store.py`, `docker-compose.yml`, `scripts/analyze.sh`, `docs/specs/035-vercel-migration` |
| `.agents/skills/` mirrors `.claude/skills/` | `diff -q` per file | **PARTIAL — see note** | the six files changed by this spec now match. Pre-existing drift was found and deliberately left alone |

**Mirror note (pre-existing drift, not introduced here).** `.agents/skills/` was already out of sync before this spec: `tcw-frontend/SKILL.md` and `harness-engineering/LESSONS.md` differ (the `.agents` copies are older — LESSONS.md 114 lines vs 159, and an older L-004), and five skills present under `.claude/skills/` are missing from `.agents/` entirely (`improve-animations`, `apple-design`, `review-animations`, `animation-vocabulary`, `emil-design-eng`). Only the six files this spec touched were mirrored, per "no opportunistic refactors". Owner: user — needs its own decision about whether `.agents/` should be a full mirror or a symlink.

## Slice 6 — scope extension found during final sweep (deviation, logged)

The slice-5 file list came from a grep narrower than the final repo-wide sweep. Widening the
pattern surfaced live surfaces the spec had not listed. Treated as a mechanics-only extension of
the same intent (correct live context that dangles at GCP), not a new requirement.

| Surface | Action | Result |
|---|---|---|
| `backend/pipelines/crawl_all.py` docstring ("Cloud Run Job entrypoint … write to GCS") | rewritten — it is now the local/CLI entrypoint; production runs `/cron/crawl` | **PASS** (module imports in final run) |
| `backend/api/main.py`, `backend/api/deps.py`, `backend/library/index.py` docstrings ("Cloud Run posture/statelessness", "GCS client wrapper") | reworded to "serverless" / "object store" | **PASS** |
| `docs/frontend-structure.md` (10 GCP references incl. §7.3 Deploy, the FE/BE comparison table, and open question #7) | rewritten for Vercel; question #7 marked resolved by spec 035 | **PASS** — `grep` for GCP terms returns nothing |
| `docs/backend-structure.md` §8 deps, §9 deployment mapping, §11 provenance | rewritten; the AWS→GCP translation table is now AWS→Vercel/Cloudflare, and the "replace boto3 with google-cloud-storage" row corrected — the code is back on `boto3` because R2 speaks S3 | **PASS** for those sections |
| `docs/backend-structure.md` remainder (§1 tree, §3/§4 flows, §5 layout) | **NOT rewritten** — accuracy banner added instead | see note |

**Why `backend-structure.md` was banner'd rather than scrubbed.** It is cited as a live reference
doc in `CLAUDE.md` and `AGENTS.md`, but it has drifted from the code far beyond GCP. Verified
absent from `backend/` on 2026-08-11: `app.py`, `core/gemini.py`, `skills/`, `chat/orchestrator.py`,
`chat/routes.py`, `chat/gemini_client.py`, `search/cache.py` — seven modules the doc's tree and
diagrams describe. Scrubbing only its GCP wording would leave a doc that *looks* freshly maintained
while still routing readers to modules that do not exist. A banner naming the verified-missing
modules is the honest treatment; a full rewrite is its own task. Owner: user.

## Final residue sweep

`grep -rn "gcs" backend --include="*.py"` → **zero**. Repo-wide GCP-term sweep (excluding
`docs/specs/`, `migration-oci-proposal.md`, `LESSONS.md`) returns only:
- `CLAUDE.md:112` / `AGENTS.md:111` — explicit "spec 035 superseded …" records (intentional)
- `.claude/` + `.agents/` `tcw-cloud-infra/SKILL.md:39` — "replacing the old Cloud Run Job + Cloud Scheduler pair" (intentional orientation)
- `backend/api/routes/cron.py:6-7` — "Replaces the Cloud Run Job + Cloud Scheduler pair (spec 035 slice 5)" (intentional design rationale)
- `backend/api/main.py:35` — **the unresolved CORS entry below**

## Out-of-spec finding (raised, not acted on)

`backend/api/main.py` `allow_origins` still lists two dead Cloud Run frontend URLs
(`tech-content-frontend-dehga6lnuq-an.a.run.app`,
`tech-content-frontend-853267676956.asia-northeast1.run.app`). That is GCP residue in **live
code on a security control**, outside slice 5's "context documents" scope. Not changed.
Owner: user decision.

## Not verified

- `fallback.md`'s rollback procedure has **not** been executed or rehearsed; its checkbox stays unchecked.
- Post-deploy behaviour (Vercel build, the next 23:00 UTC cron run) is unverified — nothing has been committed or pushed.
