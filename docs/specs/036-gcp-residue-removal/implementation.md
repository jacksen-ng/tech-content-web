# Implementation — GCP residue removal

- **Proposed branch:** `chore/036-gcp-residue-removal` <!-- creating it is a git action, approved per-action at Phase 8 -->

## Slices

Ordered so the riskiest change (slice 4, on the nightly crawl path) lands after the
cheap deletions have already proven the import graph is intact.

### Slice 1 — Delete the four dead GCP-only files
Touched surface: repo root, `scripts/`, `backend/pipelines/`, `docs/` → **tcw-cloud-infra**

| Path | Why dead |
|---|---|
| `gh-deployer-key.json` | SA private key; account deleted with the project. Gitignored — **unrecoverable once deleted** |
| `scripts/bootstrap-gcp.sh` | Provisions GCP resources; no GCP project exists |
| `backend/pipelines/copy_gcs_to_r2.py` | One-shot migration; parity verified in spec 035 (608 objects / 12,939,666 bytes both sides, `PARITY OK`) |
| `docs/deployment-gcp.md` | Superseded by the Vercel deployment |

Each deletion is a dead-rule action requiring its own approval at execution time. This
spec does not pre-approve any of them.

### Slice 2 — Drop the orphaned dependency and settings
Touched surface: `backend/` → **tcw-backend**

- `backend/requirements.txt:4` — remove `google-cloud-storage>=2.18`. It is the only
  `from google.cloud import storage` in the repo and that import lives in the file deleted
  in slice 1.
- `backend/core/config.py:21-23` — remove `GCP_PROJECT_ID`, `GCP_REGION`, `GCS_BUCKET`.
  All three are referenced only by the slice-1 migration script. `S3_BUCKET` (line 26)
  stays and is what live code actually uses.

### Slice 3 — Rewire the local tooling off gcloud ADC
Touched surface: `scripts/`, repo root → **tcw-cloud-infra**

- `scripts/analyze.sh` — drop `adc_dir`, both ADC preflight checks (lines 26–36), and the
  `-v "${adc_dir}:/root/.config/gcloud:ro"` mount. Replace the ADC preflight with a check
  that `.env` carries the `S3_*` variables the analyzer needs, keeping the existing
  warn-don't-fail style used for `GEMINI_API_KEY`. Update the header comment, which
  currently documents `gcloud auth application-default login` as a prereq.
- `docker-compose.yml` — remove the `GOOGLE_APPLICATION_CREDENTIALS` environment entry
  (line 20) and the `${HOME}/.config/gcloud` volume (line 24). The `env_file: .env`
  already supplies `S3_*`; no substitute plumbing is needed.

### Slice 4 — Rename `core/gcs.py` → `core/object_store.py`
Touched surface: `backend/core`, `backend/scraper`, `backend/library`, `backend/api`,
`backend/analyzer` → **tcw-backend**, **tcw-data-knowledge**

Pure rename. The module body is unchanged — it is already boto3 against an
S3-compatible endpoint. Update the module docstring's stale "object key conventions"
framing only where it says GCS.

Six importers, each a one-line change (`from core import gcs` → `from core import
object_store`) plus their call sites (`gcs.` → `object_store.`):

1. `backend/scraper/storage.py:23`
2. `backend/scraper/sources/anthropic.py:22`
3. `backend/scraper/sources/base.py:37`
4. `backend/library/index.py:30`
5. `backend/api/routes/cron.py:18`
6. `backend/analyzer/storage.py:21`

`library/index.py` additionally carries `PostRecord.gcs_key` (declared line 49; used at
138, 140, 182) — a **dataclass field**, not the module alias. Rename it to `object_key`.
Verified safe: it never reaches the wire (`PostSummary`/`PostDetail` in
`api/schemas/library.py` do not declare it; the route converts through
`_record_to_summary`) and is never persisted (`PostRecord` is rebuilt in memory on every
TTL refresh; `asdict` is applied to `RawPost` and `BlogFeatures`, not to it). Change these
four by hand — a global `s/gcs/object_store/` would hit the module alias and the field
name alike, and `object_store_key` is not the name we want.

Also sweep docstrings across these files for "GCS" wording that the rename makes wrong —
e.g. `scraper/storage.py`'s `save_post` docstring says "Write a RawPost as JSON to its
canonical GCS key", and `core/gcs.py`'s `raw_blog_key` says "the canonical key for a
scraped blog post" under a GCS-titled module. This is the L-008 sweep: the rename removes
the framing that made the surrounding wording defensible.

The file move is a delete+create pair. Removing the old `core/gcs.py` needs its own
approval at execution time.

### Slice 5 — Correct the always-on context documents
Touched surface: repo-root docs, `.claude/skills/`, `.agents/skills/` → all domain skills

- `CLAUDE.md` — routing-table rows 17/18 (they point at Cloud Run, GCS, Secret Manager,
  `.github/workflows`, `bootstrap-gcp.sh`; `.github/` is now empty, 0 files); the
  reference-docs line 24 (drops `docs/deployment-gcp.md`); the §1 paragraph line 32
  ("live on Cloud Run"); the §8 settled-decisions line 112 ("GitHub Actions + SA-key CI",
  "Cloud Run deploy, per-target workflow split"). Settled decisions are *superseded*, not
  erased — record that spec 035 replaced them, so the history stays legible.
- `.claude/skills/tcw-cloud-infra/SKILL.md` — full rewrite. The domain still exists; the
  platform changed to Vercel (two projects, `hnd1`) + Cloudflare R2 + Upstash Redis, with
  Vercel Cron replacing Cloud Scheduler and Vercel's Git integration replacing GitHub
  Actions. Its frontmatter `description` and Ground-truth anchors both name GCP files that
  no longer exist.
- `.claude/skills/harness-engineering/SKILL.md` — routing-table rows 211/212 and the
  line-108 fallback example ("redeploy previous Cloud Run revision").
- `.claude/skills/tcw-backend/SKILL.md`, `tcw-data-knowledge/SKILL.md`, `tcw-db/SKILL.md`
  — GCS/Cloud Run references.
- `AGENTS.md`, `backend/CLAUDE.md`, `docs/CLAUDE.md`, `scripts/CLAUDE.md`,
  `frontend/CLAUDE.md`. `scripts/CLAUDE.md` documents both slice-1/3 scripts and needs
  its table rebuilt.
- Mirror every changed file into `.agents/skills/` — it is a **copy, not a symlink**
  (verified: `.agents/skills/` holds real directories).

## Authorized Tier-2 actions

- Editing the files named in slices 2, 3, 4 (edits only), and 5.
- Creating `backend/core/object_store.py`.
- Writing this spec set and `testresults.md`.
- Running verification commands in containers (`docker build`, `docker run --rm`).

Explicitly **not** authorized here (each needs its own approval when reached): deleting
any of the four slice-1 files, deleting `backend/core/gcs.py` after the rename, and every
git action in Phase 8.

## Deviation log

1. **Slice 4 criteria strengthened before implementing.** The original `testing.md` proved the
   rename with "the six importers import cleanly". That cannot fail under the failure mode it
   guards — Python resolves a stale `gcs.` name only when the line executes. Added three criteria
   that execute the call sites. Same root cause as L-016; that lesson was bumped to `hits: 2`.
2. **`PostRecord.gcs_key` renamed to `object_key`** (not in the original slice-4 text). Verified
   internal-only first: absent from `PostSummary`/`PostDetail`, and `PostRecord` is rebuilt in
   memory each TTL refresh rather than persisted.
3. **Slice 6 added.** The final repo-wide sweep found live surfaces the slice-5 list missed:
   four backend docstrings, `docs/frontend-structure.md`, and parts of `docs/backend-structure.md`.
   Mechanics-only extension of the same intent; requirement semantics unchanged.
4. **`docs/backend-structure.md` was banner'd, not scrubbed** — it has drifted from the code well
   beyond GCP (seven modules in its tree do not exist). Scrubbing only the GCP words would have
   made a stale doc look maintained. Escalated to the user rather than absorbed here.
5. **`.agents/skills/` mirrored only for this spec's six files.** The mirror was already stale
   before this work (`tcw-frontend/SKILL.md`, `LESSONS.md`, plus five skills missing entirely).
   Left alone per "no opportunistic refactors"; reported instead.
6. **`/security-review` run inline rather than via sub-agents.** The skill prescribes parallel
   sub-tasks; session rules forbid spawning agents unless the user asks. The full diff was
   reviewed directly. Result: no vulnerabilities; one improvement (the host gcloud-credential
   mount into the compose container is gone).
