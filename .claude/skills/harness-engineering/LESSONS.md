# LESSONS — tech-content-web

Self-maintained by the harness (Phase 0 reads, Phase 9 writes). Keep entries terse; the
`rule:` line is what Phase 0 applies — imperative and checkable.

**Hygiene (applied at every Phase 9):**
- Same root cause → bump `hits` on the existing entry; never duplicate.
- `hits ≥ 2` → propose promotion (Tier 1) to a CLAUDE.md red line or a hook → `status: promoted`.
- Cap: 30 `active` entries. At the cap, mark the oldest non-recurring entry `status: expired`
  (kept in the file; physically deleting lines is a delete → user approval).
- `status: stale` = contradicted by live code (set during Phase 0/4); verify, then fix or expire.

Format per entry: status / hits / dates / surface / symptom / root cause / rule.

---

## L-001 — Run frontend build/lint in the container, not the host
- status: promoted           <!-- now a CLAUDE.md §5 rule -->
- hits: 1
- dates: 2026-06-22
- surface: tcw-frontend / tcw-cloud-infra
- symptom: ran `npm run build` / `npm run lint` on the host; user flagged "你有在 docker 里 build 吗".
- root cause: treated the "tooling in Docker" rule as Python-only; host `node_modules` is the wrong arch vs the linux deploy image, so a host build proves nothing about deploy.
- rule: run frontend build/lint inside the container (`docker compose build` / the Dockerfile `builder` stage), never on the host.

## L-002 — `build` ≠ `run`: recreate the container to see a code change
- status: promoted           <!-- now a CLAUDE.md §5 rule -->
- hits: 1
- dates: 2026-06-22
- surface: tcw-cloud-infra / tcw-frontend
- symptom: rebuilt the image but `localhost:3000` still showed the OLD UI; wasted time doubting the edits and grepping image internals.
- root cause: `docker compose build` only produces a new image; the already-running container kept serving the old one.
- rule: to verify a code change in the running app, recreate the container — `docker compose up -d --build <service>` — then hard-refresh. A passing build is not a running app.

## L-003 — `docker run` needs `-i` to consume a heredoc script
- status: active
- hits: 1
- dates: 2026-06-22
- surface: tcw-backend (verification tooling)
- symptom: `docker run … python - <<'PY'` exited 0 with NO output; looked like a pass but the script never ran.
- root cause: without `-i`, docker does not forward stdin into the container, so `python -` read an empty program.
- rule: when piping a heredoc/stdin script into `docker run`, always pass `-i` (`docker run --rm -i …`); confirm real output before trusting the exit code.

## L-004 — Don't leave entity/vendor attribution to the model; ground it or lock it
- status: active
- hits: 1
- dates: 2026-07-10
- surface: tcw-backend (agents / prompts / grounding gate)
- symptom: gpt-5.4-nano generated an article stating "Claude Code is OpenAI's" and conflated Codex with GitHub Copilot; KnowledgeAgent + the Grounding Gate did not catch it.
- root cause: vendor/name attribution was left entirely to the model's parametric knowledge — the grounding gate judges *availability*, never attribution, and on the generate path only runs when `web_search=True` (`main_agent.py:379`), so drafts ship ungrounded and a weak model hallucinates who-makes-what.
- rule: for the closed in-domain entity set (tools/vendors), lock authoritative facts in-context ALWAYS-ON (not behind a UI toggle), each with `source_url` + `verified_at`, and let fresher grounded evidence win on conflict; never leave vendor/name attribution to model parametric knowledge. Durable fix = always-ground draft facts (roadmap Phase 1). Cross-project: applies to any LLM content app.

## L-006 — Never write a verification outcome before the check has actually run
- status: active
- hits: 1
- dates: 2026-07-17
- surface: harness Phase 6 (testresults docs) / any spec
- symptom: while drafting 022's testresults.md, the manual UI rows were pre-filled as "PASS (user)" before the user had opened the browser; self-caught and reverted to PENDING in the same phase.
- root cause: drafting the results table from the testing.md template invites filling every row in one pass — anticipated outcomes leak into cells whose method has not executed; a plausible-looking table then reads as evidence.
- rule: a testresults row may be written as PASS/FAIL only after its stated method has actually run; everything else is recorded as PENDING with who owns the check. Draft the table with statuses, never with anticipated results. Cross-project: applies to any repo with a verify-then-report loop.

## L-007 — Env changes for a Cloud Run service must cover EVERY workflow that deploys it
- status: active
- hits: 1
- dates: 2026-07-17
- surface: tcw-cloud-infra / .github/workflows
- symptom: spec 022 updated deploy-backend.yml's env line but missed deploy.yml (manual fallback), which deploys the same tech-content-backend service — a manual fallback run would have wiped ANTHROPIC_* and restored gpt-4o. Caught by the partial code-review gate.
- root cause: grounding for the infra slice searched by filename (deploy-backend.yml) instead of by service name; the per-target workflow split means one service can be deployed by more than one workflow.
- rule: before editing deploy env/config for a service, `rg <SERVICE_NAME> .github/workflows/` and apply the change to every workflow that deploys it; verify parity with a single grep across all workflow files.

## L-008 — Removing a hedge/disclaimer requires sweeping every claim it licensed
- status: active                <!-- hits >= 2: promotion proposed to user (spec 031 report) -->
- hits: 2
- dates: 2026-07-18, 2026-07-18 (spec 031: 分析設計 subtitle count 「次の2枚」 went stale when a third result slide was added — same family: framing copy not re-audited when the slide set changed; fix used count-free wording)
- surface: tcw-frontend (/slide deck) / any doc surface
- symptom: spec 030 replaced the 分析設計 subtitle "結果は今後の検証対象" with a pointer to real results; the gate then found the same slide's variable lists and the later 期待される知見 slide still spoke prospectively and contradicted the actual model — the hedge had been the only thing making them defensible.
- root cause: a hedge sentence licenses loose adjacent content; deleting the hedge without re-auditing everything in its scope leaves stale claims that are now assertions.
- rule: when removing a "preliminary/pending/TBD" hedge, grep the surface for every sibling claim the hedge covered and re-verify each against the now-real source of truth before shipping. Cross-project: applies to any doc/deck/UI with scoped disclaimers.

## L-009 — Presentation guards: re-round sums, derive annotations from the stats source
- status: active                <!-- hits >= 2: promotion proposed to user (spec 031 report) -->
- hits: 2
- dates: 2026-07-18, 2026-07-18 (spec 031: dashed connector x-positions hardcoded while bar geometry derived live — same root cause: presentation layer freezing what must derive from the stats source; fixed by deriving from segment bounds + extracting shared load_segments)
- surface: qiita-ai-coding-analysis scripts (chart layer)
- symptom: gate found `sum(rounded) != 100.0` strict float equality (false-positives on ~8% of valid triples), a "totals 100%" caption with no guard at all in the sibling script, and hardcoded 有意でない/負の関連 flags that would silently go stale on a data refresh.
- root cause: chart code treated display constants as forever-fixed and used exact float comparison on rounded sums.
- rule: guard displayed totals with `round(sum(rounded), 1) != target`, and derive significance/direction annotations from the stats JSON (p-values, coefficient signs) — never hardcode them next to live-loaded numbers.

## L-010 — JP copy punctuation width must be normalized deterministically
- status: active
- hits: 1
- dates: 2026-07-18
- surface: results.md / figure scripts / frontend JP copy
- symptom: new JP sections landed with half-width (): against the file's full-width convention; Edit-tool anchor matches also failed on width mismatches during the same slice.
- root cause: emitted colon/paren width is not reliably controllable at authoring time; visual inspection cannot distinguish : from ：.
- rule: after adding JP copy, run a codepoint-level normalization pass (explicit chr(0xFF1A)/chr(0xFF08)/chr(0xFF09) replacements) over the touched files and match the surrounding file's convention; when Edit anchors fail on JP text, suspect punctuation width first and splice by line number instead.

## L-005 — Unanchored gitignore dir patterns swallow nested source; local builds hide it
- status: active
- hits: 1
- dates: 2026-07-17
- surface: repo config / tcw-cloud-infra / tcw-frontend
- symptom: deployed `/research` 404'd while the page worked in every local check; `frontend/app/research/` and `frontend/components/research/` had never entered git (spec 020).
- root cause: `.gitignore` pattern `research/` without a leading slash matches ANY directory named `research` at any depth, silently swallowing new source dirs that share the name; local Docker builds use the working tree (files present) but CI builds from the git checkout (files absent), so every local verification passed while the deploy artifact was missing the route. The `!docs/research/` negations added in dc363ca were a first hit of the same root cause treated as a one-off.
- rule: anchor root-only ignore patterns with a leading slash (`/research/`); after creating any new file or directory, confirm `git status` actually lists it BEFORE claiming the slice shippable — a green local build never proves the files are tracked. Cross-project: applies to any repo where CI builds from checkout.
