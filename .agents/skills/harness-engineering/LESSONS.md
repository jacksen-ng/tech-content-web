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

## L-004 — Report unavailable quality gates explicitly
- status: active
- hits: 5
- dates: 2026-07-05, 2026-07-14, 2026-07-14, 2026-07-14, 2026-07-16
- surface: harness-engineering / tcw-frontend
- symptom: project-preferred `/code-review` and `/security-review` gates were referenced by the harness but not callable in the current tool surface.
- root cause: callable slash-command review/security tools are environment-dependent; assuming they exist would silently skip Phase 7.
- rule: before claiming Phase 7 passed, verify review/security tools are callable; if unavailable, record the gap, run focused local checks, and report the gate as unavailable rather than passed.

## L-005 — Trace grounding policy through the live guided-workflow branch
- status: active
- hits: 1
- dates: 2026-07-10
- surface: tcw-backend / grounding
- symptom: the lock-in plan says draft generation always grounds factual claims, while the live guided-workflow branch gathers evidence only when `web_search=True`.
- root cause: the intended grounding policy was read without tracing the runtime condition that decides whether `_workflow_evidence(...)` is called.
- rule: before relying on a grounding policy, trace the live generation branch and flag any intent-versus-code conflict; never let a static prompt guardrail conceal the gap.

## L-006 — Separate scoped lint from a red repository baseline
- status: active
- hits: 4
- dates: 2026-07-14, 2026-07-14, 2026-07-14, 2026-07-14
- surface: tcw-frontend / verification
- symptom: project-wide ESLint failed on existing effect-state rules even though the new homepage and shell files passed focused lint.
- root cause: the repository lint baseline was already red, so a whole-project result could not distinguish changed-file regressions from inherited findings.
- rule: run both project-wide and changed-file lint in the frontend container; report inherited findings explicitly and never label a red repository baseline as a changed-scope failure.

## L-007 — Audit visual polish for unnecessary containers and metadata
- status: promoted
- hits: 1
- dates: 2026-07-14
- surface: tcw-frontend / visual design
- symptom: the first polish pass made the workspace feel split, left too much homepage microcopy, and turned navigation into a detached floating object.
- root cause: visual richness was added through repeated containers and labels without a final subtractive hierarchy review.
- rule: after a visual polish pass, audit container count and microcopy; use one outer surface per task area, and keep a decorative label only when it adds information the heading does not.

## L-008 — Avoid zsh special variable names in verification scripts
- status: active
- hits: 1
- dates: 2026-07-16
- surface: harness-engineering / verification tooling
- symptom: sequential scope-check scripts failed after assigning zsh's special `path` and read-only `status` variables.
- root cause: generic shell variable names were chosen without accounting for zsh's tied and read-only special parameters.
- rule: in zsh verification scripts, use task-specific names such as `research_file` and `worktree_status`; never assign `path` or `status`.

## L-009 — Lock intentional display-heading line breaks
- status: active
- hits: 1
- dates: 2026-07-16
- surface: tcw-frontend / visual design
- symptom: the homepage title split the word `読まれる` across two visual lines at the supported 1280px viewport.
- root cause: the colored second phrase remained inline, so responsive wrapping ignored the intended semantic line boundary.
- rule: when a display heading has intentional phrase-level lines, encode the line boundary in layout and verify it with a supported-viewport screenshot.

## L-010 — Keep critical SSR content visible before hydration
- status: active
- hits: 1
- dates: 2026-07-16
- surface: tcw-frontend / entrance animation
- symptom: Motion serialized hidden initial opacity and transforms into the homepage server HTML, so the navigation and title could remain invisible if JavaScript failed to hydrate.
- root cause: critical semantic content used client animation initial values without inspecting the server-rendered fallback.
- rule: never serialize a hidden animation initial state into critical SSR content; inspect the raw server HTML and prefer CSS keyframes or another fallback that reaches a visible state without hydration.

## L-011 — Validate CJK labels in the rendered container artifact
- status: active
- hits: 1
- dates: 2026-07-18
- surface: qiita-ai-coding-analysis / report visualization
- symptom: a Matplotlib chart rendered all Japanese labels as missing-glyph boxes despite importing the Japanese-font helper.
- root cause: package-level font registration did not guarantee a usable CJK glyph font in the disposable Linux container.
- rule: for CJK report charts, visually inspect the generated PNG; if glyphs are missing, mount a permitted read-only system font and apply it directly to every chart text element.
