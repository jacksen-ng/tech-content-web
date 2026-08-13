# Requirement — GCP residue removal

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 036-gcp-residue-removal

## Problem / why now

Spec 035 migrated the stack off GCP to Vercel + Cloudflare R2 + Upstash. The migration
left the runtime correct but the repo dishonest: dead GCP-only files still ship, a
one-shot migration script still pins `google-cloud-storage`, two local tools still mount
gcloud ADC, the object-storage module is still named `gcs.py` while its body is boto3,
and several always-on context documents still assert the app runs on Cloud Run.

On 2026-08-10/11 all four GCP projects were deleted (`DELETE_REQUESTED`, billing account
now has zero linked projects). Two consequences make this urgent rather than cosmetic:

1. `scripts/analyze.sh` and the `backend` compose service are now **actively broken** —
   both require `gcloud auth application-default login` credentials that can no longer
   be issued.
2. `CLAUDE.md` still tells every future task that the backend is "live on Cloud Run" and
   lists "Cloud Run deploy, per-target workflow split" among settled decisions. Live
   context that is factually wrong keeps misdirecting work (the L-008 failure family:
   a superseded framing left in place turns adjacent statements into false assertions).

Production is unaffected and verified: backend `/health` 200, cron heartbeat
`2026-08-10T23:02:05Z` with `fetched=3 saved=3 failures=[]` — the first crawl after the
GCP projects were deleted.

## In scope

- Delete four dead GCP-only files: `gh-deployer-key.json`, `scripts/bootstrap-gcp.sh`,
  `backend/pipelines/copy_gcs_to_r2.py`, `docs/deployment-gcp.md`.
- Drop the dependency and settings that only that migration script used:
  `google-cloud-storage` in `backend/requirements.txt`; `GCP_PROJECT_ID` / `GCP_REGION` /
  `GCS_BUCKET` in `backend/core/config.py`.
- Rewire `scripts/analyze.sh` and `docker-compose.yml` off gcloud ADC onto the `S3_*`
  environment variables already present in the root `.env`.
- Rename `backend/core/gcs.py` to `backend/core/object_store.py` and update its six
  importers.
- Correct the always-on context documents that still describe a GCP deployment:
  `CLAUDE.md`, `AGENTS.md`, `backend/CLAUDE.md`, `docs/CLAUDE.md`, `scripts/CLAUDE.md`,
  `frontend/CLAUDE.md`, `.claude/skills/tcw-cloud-infra/SKILL.md` (full rewrite),
  `.claude/skills/tcw-backend|tcw-data-knowledge|tcw-db/SKILL.md`,
  `.claude/skills/harness-engineering/SKILL.md` (routing table + one fallback example),
  and the `.agents/skills/` copies.

## Out of scope

- **`docs/specs/001`–`035` are not touched.** Their GCP references are dated records of
  what was true. Spec 035 *is* the GCP-to-Vercel migration record — scrubbing GCP from it
  would destroy the document that justifies this one. Same for
  `docs/migration-oci-proposal.md` and `.claude/skills/harness-engineering/LESSONS.md`
  (L-007 and L-015 describe real past GCP events and stay as written).
- `frontend/package-lock.json` — false positive (`lightningcss` contains the substring
  `gcs`).
- The broken `openai-codex` scraper source (upstream moved its docs to
  `learn.chatgpt.com`). Unrelated to GCP; needs its own spec.
- Changing which LLM provider the offline narrator uses. `GEMINI_API_KEY` will stop
  working when the deleted `gen-lang-client-0186609897` project is physically purged, but
  the narrator's provider choice is a separate decision.
- Any change to the runtime request path. Production already has zero GCP dependencies.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** n/a. No frontend source changes. `frontend/CLAUDE.md` is a context
  document only.
- **Backend/API:** `core/gcs.py` → `core/object_store.py` is a pure rename; the module
  body (boto3 against an S3-compatible endpoint) is unchanged, so every public function
  (`raw_blog_key`, `exists`, `upload_json`, `download_text`, `list_keys`, `list_slugs`)
  keeps its signature. Six importers update their import line *and* their call sites:
  `scraper/storage.py`, `scraper/sources/anthropic.py`, `scraper/sources/base.py`,
  `library/index.py`, `api/routes/cron.py`, `analyzer/storage.py`. `PostRecord.gcs_key`
  in `library/index.py` is a dataclass field rather than the module alias and is renamed
  separately to `object_key`; it is internal-only (absent from the wire schemas, never
  persisted), so no contract moves.

  The cron crawl path (`/cron/crawl` → `run_all` → `storage.save_post` → object store) is
  on this chain, and it is the primary risk of the whole spec — not because the rename is
  hard, but because of how its failures surface. A missed `gcs.` call site raises
  `NameError` only when that line executes, and `runner.run_all` wraps both loops in
  `except Exception`: fetch failures land in the heartbeat's `failures` list, but **save
  failures are only logged**. A missed call site in the shared `save_post` write path
  therefore yields a heartbeat reading `fetched: N, saved: 0, failures: []` — one digit
  from a healthy no-new-posts run — while the endpoint still returns 200 and `/health`
  stays green. Nothing alerts. Verification must execute the call sites, not merely import
  the modules.

  No API contract, no agent-loop, and no quality-number surface is touched.
- **Data/DB:** No data is read, written, moved, or deleted in R2. The `raw-blogs/` layout
  and the six locked sources are untouched. `GCS_BUCKET` is removed as a *setting name*
  only — the live bucket is addressed by `S3_BUCKET`, which is unchanged.
- **Cross-cutting:**
  - *Deps:* removal only (`google-cloud-storage`). No package is added, so the
    verify-before-add gate does not apply.
  - *Security:* deleting `gh-deployer-key.json` removes a plaintext service-account
    private key from disk. Its account was deleted with the project, so it is already
    dead — but the file is gitignored and has never been committed, so **deleting it is
    unrecoverable**. That is acceptable and intended; it is recorded here so the choice
    is explicit rather than discovered later.
  - *Domain scope:* unchanged — no new vertical, no new data source.
  - *Blast radius:* the nightly 23:00 UTC crawl (slice 4) and two local developer tools
    (slice 3). Nothing user-facing.

## Acceptance criteria

1. None of the four deleted paths exists, and no *live* file (outside `docs/specs/`)
   references `bootstrap-gcp.sh`, `copy_gcs_to_r2`, or `deployment-gcp.md`.
2. The backend image builds and the FastAPI app imports with `google-cloud-storage`
   absent from `requirements.txt`.
3. `scripts/analyze.sh` and `docker-compose.yml` contain no gcloud/ADC reference, and a
   container started with only `--env-file .env` can list objects from R2.
4. `backend/core/gcs.py` no longer exists, `backend/core/object_store.py` does, no
   backend file imports `core.gcs`, and the object-store round trip still works against
   live R2.
5. `git status` lists `backend/core/object_store.py` and the new spec directory as
   tracked-or-untracked-but-present (L-005: a green local run never proves the files
   entered git).
6. No live context document asserts the app runs on Cloud Run, and every routing-table
   row that pointed at GCP surfaces now points at the real ones (Vercel / R2 / Upstash).
7. `.agents/skills/` matches `.claude/skills/` for every file changed in slice 5.

## Delegated decisions

- **`scripts/analyze.sh` fate** — user chose "rewire to R2" over deleting it. The script
  already runs `pipelines.rebuild_knowledge`, which reads through the object-store module
  (boto3/R2); only the credential plumbing was GCP-specific.
- **`core/gcs.py` rename timing** — user chose to do it in this spec rather than defer it
  to a separate refactor.
- **New module name** — `core/object_store.py`, recommended and accepted. Vendor-neutral,
  matching the module's own docstring ("any S3-compatible store"); avoids shadowing the
  existing `scraper/storage.py` and `analyzer/storage.py`, two of which are themselves
  importers.

## Open questions

None.
