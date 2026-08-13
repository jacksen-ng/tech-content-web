# Testing — GCP residue removal

Phase 6 runs this file top to bottom. A criterion without a verification method is not a
criterion. Per L-016, each method below names the failure mode it must go red on.

All Python/tooling runs happen inside containers (CLAUDE.md §5 / L-001). Any heredoc fed
to `docker run` uses `-i`, or the script never executes and a silent exit 0 reads as a
pass (L-003).

## Slice 1 — Delete the four dead GCP-only files

- [ ] All four paths are gone — verify via
      `for p in gh-deployer-key.json scripts/bootstrap-gcp.sh backend/pipelines/copy_gcs_to_r2.py docs/deployment-gcp.md; do test -e "$p" && echo "STILL PRESENT: $p"; done; echo done`
      *Fails if:* any path survives the deletion.
- [ ] No live file references the deleted paths — verify via
      `grep -rn "bootstrap-gcp\|copy_gcs_to_r2\|deployment-gcp" . --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=docs/specs --exclude-dir=reports --exclude-dir=research`
      Expected: no hits outside `docs/specs/` (which is deliberately preserved history).
      *Fails if:* a live doc or script still points at a file that no longer exists —
      the dangling-reference mode this criterion exists to catch.

## Slice 2 — Drop the orphaned dependency and settings

- [ ] The backend image builds without `google-cloud-storage` — verify via
      `docker build -t tcw-036:test ./backend`
      *Fails if:* any module still imports `google.cloud`, since the package is no longer
      installed in the image.
- [ ] The FastAPI app imports cleanly — verify via
      `docker run --rm --env-file .env tcw-036:test python -c "import api.main; print('app import OK')"`
      *Fails if:* removing the three config settings broke a reference. This is the real
      failure mode: a `settings.GCS_BUCKET` left somewhere raises `AttributeError` at
      import or first use.
- [ ] The removed names appear nowhere in backend source — verify via
      `grep -rn "GCP_PROJECT_ID\|GCP_REGION\|GCS_BUCKET\|google.cloud" backend --include="*.py" --include="*.txt"`
      Expected: no output.

## Slice 3 — Rewire the local tooling off gcloud ADC

- [ ] No gcloud/ADC reference remains — verify via
      `grep -n "gcloud\|application_default\|GOOGLE_APPLICATION_CREDENTIALS" scripts/analyze.sh docker-compose.yml`
      Expected: no output.
- [ ] A container with only `--env-file .env` can reach R2 — verify via
      `docker run --rm --env-file .env tcw-036:test python -c "from core import object_store; print(len(object_store.list_keys('raw-blogs/')))"`
      Expected: a count ≥ 627 (the object count observed on 2026-08-11).
      *Fails if:* the `S3_*` variables do not actually reach the container — precisely the
      breakage the removed ADC mount used to mask. A method that only grepped the script
      could not distinguish "gcloud removed" from "credentials now missing entirely".
- [ ] `docker compose config` still parses after the volume/env removal — verify via
      `docker compose config --quiet && echo "compose OK"`
      *Fails if:* the YAML edit left a dangling key or an empty `environment:` block.

## Slice 4 — Rename `core/gcs.py` → `core/object_store.py`

- [ ] The old module is gone and the new one exists — verify via
      `test -e backend/core/gcs.py && echo "OLD STILL PRESENT"; test -e backend/core/object_store.py && echo "NEW PRESENT"`
- [ ] The string `gcs` appears nowhere in backend source — verify via
      `grep -rniE "\bgcs\b|\bgcp\b" backend --include="*.py"`
      **Must be case-insensitive.** A case-sensitive `grep -rn "gcs"` passes while uppercase
      `GCS` survives in docstrings — that exact hole let eleven docstring references through
      on the first run of this spec before the criterion was corrected.
      Expected: **no output at all**. This single check is the strongest one in the spec:
      it covers the import lines, every `gcs.<fn>()` call site, the `gcs_key` dataclass
      field, and leftover "GCS" docstring wording in one pass, because all four are the
      same three characters. *Fails if:* any of the three distinct roles `gcs` plays was
      missed.
- [ ] The call sites inside function bodies actually execute — verify via
      `docker run --rm --env-file .env tcw-036:test python -c "from scraper.runner import SOURCES; from core import object_store; [print(s.name, len(object_store.list_slugs(s.name))) for s in [c() for c in SOURCES]]"`
      Expected: six lines, each with a non-zero slug count.
      *Fails if:* a `gcs.list_slugs` call site was missed in `base.py` (three separate
      classes at lines 127 / 253 / 360) or `anthropic.py`. **Import success cannot catch
      this** — Python resolves a stale `gcs.` name only when the line executes, and the
      crawl executes it once a day. This criterion exists because `runner.run_all` catches
      per-source exceptions and, for save failures, does not even record them in
      `failures` — so the nightly heartbeat could read `fetched: N, saved: 0,
      failures: []`, which is one digit away from a healthy no-new-posts run.
- [ ] The shared write path resolves — verify via
      `docker run --rm --env-file .env tcw-036:test python -c "import inspect, scraper.storage as s; src=inspect.getsource(s.save_post); assert 'gcs' not in src, 'STALE gcs REF IN save_post'; print('save_post clean')"`
      *Fails if:* `scraper/storage.py`'s three call sites (lines 40/41/43) were missed.
      This is the highest-consequence miss in the spec: `save_post` is the single write
      path shared by all six sources, and its exception handler in `runner.py` only logs.
- [ ] Every renamed importer actually imports — verify via
      `docker build -t tcw-036:test ./backend && docker run --rm --env-file .env tcw-036:test python -c "import api.main, scraper.runner, scraper.storage, scraper.sources.anthropic, scraper.sources.base, library.index, analyzer.storage; print('all importers OK')"`
      *Fails if:* any of the six importers was missed. Named individually rather than
      relying on `api.main` alone: `analyzer.storage` is genuinely off the FastAPI import
      graph (nothing under `api/` imports `analyzer`), so `import api.main` would never
      load it. The scraper chain *is* reachable (`api.main` → `api/routes/cron.py` →
      `scraper.runner` → the six sources), but importing a module only proves its import
      line was fixed — it cannot prove the `gcs.` call sites inside its function bodies
      were, since those raise `NameError` only when executed.
- [ ] The object store still round-trips against live R2 — verify via
      `docker run --rm --env-file .env tcw-036:test python -c "from core import object_store as o; k='raw-blogs/'; ks=o.list_keys(k); print(len(ks)); print(o.exists(ks[0])); print(len(o.download_text('cron-heartbeat.json')))"`
      Expected: count ≥ 627, `True`, and a non-zero heartbeat length.
      *Fails if:* the rename broke the boto3 client construction or the key helpers.
      Read-only by design — no write is issued against production data.
- [ ] The crawl entrypoint is intact — verify via
      `docker run --rm --env-file .env tcw-036:test python -c "from api.routes.cron import cron_crawl; from scraper.runner import run_all; print('cron chain imports OK')"`
      *Fails if:* the nightly-crawl chain broke. This is the highest-consequence path in
      the spec; the crawl only runs at 23:00 UTC, so a runtime break would otherwise be
      invisible for a day.
- [ ] `git status` lists the new module — verify via `git status --short backend/core/`
      Expected: `object_store.py` appears (untracked or staged). *Fails if:* an ignore
      pattern swallows it — L-005, where a green local run never proved the file entered
      git and CI built from a checkout that lacked it.

## Slice 5 — Correct the always-on context documents

- [ ] No live context document claims a GCP deployment — verify via
      `grep -rn "Cloud Run\|Secret Manager\|Artifact Registry\|Cloud Scheduler\|GCS" CLAUDE.md AGENTS.md backend/CLAUDE.md docs/CLAUDE.md scripts/CLAUDE.md frontend/CLAUDE.md .claude/skills/*/SKILL.md`
      Expected: no output, except where a line explicitly records a *superseded* decision
      (e.g. "spec 035 replaced Cloud Run with Vercel"), which is history and is allowed.
      Each surviving hit must be read and justified, not counted.
- [ ] Routing tables point at surfaces that exist — verify by reading the
      `tcw-cloud-infra` rows in `CLAUDE.md` and
      `.claude/skills/harness-engineering/SKILL.md`, and confirming every path named
      exists: `test -d .github && find .github -type f | wc -l` (currently 0 files, so
      `.github/workflows` must no longer be cited as an anchor).
- [ ] `tcw-cloud-infra`'s Ground-truth anchors resolve — verify via `test -e` on every
      path listed in its anchors line. *Fails if:* the rewrite left an anchor pointing at
      a deleted file, which is how a "snapshot, verify before trusting" skill silently
      becomes a liability.
- [ ] `.agents/skills/` mirrors `.claude/skills/` for every changed file — verify via
      `for f in $(cd .claude/skills && find . -name "SKILL.md"); do diff -q ".claude/skills/$f" ".agents/skills/$f" >/dev/null 2>&1 || echo "DIFFERS: $f"; done; echo compared`
      *Fails if:* the mirror was missed — `.agents/` is a copy, not a symlink, so an edit
      to one leaves the other stale.
