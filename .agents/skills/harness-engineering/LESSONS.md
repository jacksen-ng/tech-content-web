# LESSONS — tech-content-web

Self-maintained by the harness (Phase 0 reads, Phase 9 writes). Keep entries terse; the
`rule:` line is what Phase 0 applies — imperative and checkable.

## L-034 — Recovery must fence database instances, not merely equal identity rows
- status: active
- hits: 1
- dates: 2026-09-16
- surface: independent authentication recovery journals
- symptom: a restored database and old live database could have equal user rows while retaining different session revocations; a successful restore also left extra tombstones absent from the journal.
- root cause: identity-directory equality was treated as proof of an activated database state across two independently committed stores.
- rule: claim an immutable intent before mutation, bind a durable database cursor to it, publish the resulting complete state before returning credentials, and check both state and cursor at admission. Advance the cursor on logout and restore too. Test equal-directory old-source rejection, lost publication responses, post-mutation failure and restored tombstones. Keep unresolved operations blocked rather than claiming atomic DB/object-store commits.

## L-035 — Budget journal work across history, connection pools and transport cancellation
- status: active
- hits: 1
- dates: 2026-09-16
- surface: serverless recovery-journal admission paths
- symptom: initial journal checks scanned all history, stopped forever at a low revision cap, and lock waiters consumed connections needed by the lock holder; frontend timeouts did not bound backend S3 calls.
- root cause: local bounds were considered independently instead of accounting for the resources held across the entire request.
- rule: use bounded authoritative head discovery, shared locks for concurrent readers, nonblocking exclusive mutation locks, capture on the held connection, and explicit provider connect/read/retry bounds. Test concurrent readers and writers under the actual small pool size; a frontend abort does not cancel a backend worker thread.

## L-036 — Inspect local side effects of cloud provisioning CLIs
- status: active
- hits: 1
- dates: 2026-09-16
- surface: marketplace provisioning / local skill provenance
- symptom: Vercel's Neon provisioning also installed official Neon skill files and changed skills-lock.json, beyond the expected cloud resource operation.
- root cause: the integration command's transitive local behavior was not included in the initial change inventory.
- rule: inspect the working-tree delta after provisioning commands, record auto-installed skill sources separately, and do not execute their suggested dependencies or silently delete their files. Prefer disabling optional skill installation when the CLI exposes such a control.

## L-023 — Verify durable logout rather than trusting an upstream success response
- status: active
- hits: 1
- dates: 2026-09-16
- surface: tcw-frontend / authentication facade
- symptom: the pinned Better Auth signOut path returned success after swallowing session-store errors; forwarding its Cookie clearing would leave a usable server session behind.
- root cause: the facade trusted a library response without verifying the security property it promised.
- rule: fault-inject persistent lookup and revocation failures; report logout success only after durable revocation is proven, and fail unavailable without discarding the user's Cookie when it cannot be proven.

## L-024 — Idempotent identity import also needs monotonic source freshness
- status: active
- hits: 2
- dates: 2026-09-16, 2026-09-16 (independent recovery replay initially omitted target-watermark checks)
- surface: tcw-db / identity migration and recovery
- symptom: replaying an older source export could restore active status after a newer export disabled the same identity.
- root cause: record hashes detected target drift and repeats but did not order source snapshots.
- rule: persist and enforce source snapshot watermarks even for unchanged records in both import and recovery; reject older or same-time conflicting snapshots, and test stale replay after a status restriction. Promotion to a migration/recovery check is proposed, not approved.

## L-025 — Bind account-sensitive work to the exact credential used
- status: active
- hits: 1
- dates: 2026-09-16
- surface: tcw-frontend / account switching and chat admission
- symptom: a legacy chat path checked the workspace owner, then fetched a bearer separately, allowing an intervening account switch to send the old draft with the new account's token.
- root cause: identity validation and credential selection observed different session snapshots.
- rule: compare the frozen workspace owner to the user on the exact session supplying the bearer; server Cookie bridges must compare the expectation to the real session before forwarding. A client expectation is never an authentication credential.

## L-026 — Ground fixture expectations and isolate the intended rejection
- status: active
- hits: 3
- dates: 2026-09-16, 2026-09-16 (restore fixture selected a random UUID-sorted row instead of the imported identity), 2026-09-23 (spec 043 T4 expected the session body `{"mode":"better-auth"}`, which only the Supabase-mode route returns; better-auth mode answers 401 and carries the mode in `X-TCW-Auth-Mode`)
- surface: authentication and migration tests
- symptom: a JWT expected-claims list omitted the required issuer; a stale source timestamp later caused an import test to reject before reaching its intended local-status conflict.
- root cause: fixture expectations and prerequisites drifted from the approved contract after adjacent guards changed.
- rule: derive expected claims from the approved contract; select fixture identities by explicit ID, make unrelated preconditions valid when testing a specific rejection, and assert the exact reason as well as failure. Review affected fixtures whenever guard ordering changes. Promotion to a fixture-review check is proposed, not approved.

## L-027 — Confirm dependency readiness before integration tests
- status: active
- hits: 1
- dates: 2026-09-16
- surface: container integration verification
- symptom: ownership tests launched before the Redis image/service was ready and failed before exercising application behavior.
- root cause: dependency startup was treated as completion rather than as an asynchronous prerequisite.
- rule: complete image/startup operations and verify a bounded service readiness probe before dependent tests; record setup failures separately from application failures.

## L-028 — Required account-switch warnings cannot depend on hydration timing
- status: active
- hits: 1
- dates: 2026-09-16
- surface: authentication confirmation UI
- symptom: confirmation could become available before session hydration, omitting the existing-account/save warning.
- root cause: an unknown asynchronous session state was treated as absence of an existing session.
- rule: show a required account-switch/save warning unconditionally, or withhold confirmation until the relevant session state is authoritative; test delayed and unavailable session lookup.

## L-029 — Complete the first action before the destructive half of a combined control
- status: active
- hits: 1
- dates: 2026-09-16
- surface: editor recovery UI
- symptom: the save-and-reload button initially reloaded without saving the draft its label promised to preserve.
- root cause: the handler implemented only the second half of a compound action.
- rule: gate reload/navigation on successful durable save, keep the editor mounted on save failure, and verify exact content recovery through the UI after reloading.

## L-030 — A processed retrospect queue is not an unfinished-work backlog
- status: active
- hits: 1
- dates: 2026-09-16
- surface: harness Phase 9 / stop hooks
- symptom: already-recorded findings were left in the queue because the overall migration was incomplete, so the stop hook correctly reported them as unprocessed again.
- root cause: failure-processing state was conflated with acceptance/release completion state.
- rule: map every queued finding to its lesson or explicit disposition, persist that mapping in the spec, then clear the processed queue at the checkpoint. Keep unfinished acceptance criteria and the active goal open independently; clearing the queue never marks the project complete.
- application: spec 042's sixth checkpoint records the registry helper's module-mode correction as a tooling disposition, without inventing another product failure or incrementing this lesson's hit count.

## L-031 — Validate persisted identity and record contracts before recovery or reuse
- status: active
- hits: 1
- dates: 2026-09-16
- surface: tcw-backend / persisted chat schema; tcw-db / restore mappings
- symptom: incomplete chat records became default empty state, JSON arrays were classified as foreign owners, and restore replay initially lacked a reverse identity-mapping check.
- root cause: persisted input was trusted or defaulted before validating the complete schema and identity relation.
- rule: require mandatory persisted fields and validate owner shape before comparing ownership; reject inconsistent source-to-user mappings before restore writes. On malformed input, fail unavailable without replacing stored bytes, and prove transaction rollback after a prior valid write.

## L-032 — Preserve domain-specific failures through a shared transport
- status: active
- hits: 1
- dates: 2026-09-16
- surface: tcw-frontend / chat bridge and authentication errors
- symptom: the new bridge translated daily generation-budget exhaustion into the authentication cooldown message and a 60-second retry instruction.
- root cause: a shared HTTP status was treated as a shared product meaning across endpoints.
- rule: map errors using the upstream endpoint's contract as well as status; keep daily budgets distinct from short authentication cooldowns, and assert both message and retry headers without forwarding arbitrary upstream text.

## L-033 — Preserve Node dependency resolution layout in isolated builds
- status: active
- hits: 1
- dates: 2026-09-16
- surface: frontend container verification
- symptom: symlinking the build's node_modules to a volume mounted at /deps made Next unable to resolve sibling styled-jsx despite the package being present.
- root cause: Node resolves a package's real path and searches parent node_modules directories; a /deps package tree does not preserve that layout.
- rule: mount the approved dependency volume directly at the isolated build's node_modules path; do not relocate its real path through a symlink to an arbitrary directory. Distinguish setup failure from application build failure.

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
- hits: 2
- dates: 2026-06-22, 2026-09-16 (spec 042 initial Node 22 proof did not match the live frontend's Node 24 major)
- surface: tcw-frontend / tcw-cloud-infra
- symptom: ran `npm run build` / `npm run lint` on the host; user flagged "你有在 docker 里 build 吗".
- root cause: verification was assumed representative of deployment despite architecture or runtime-version differences; the original incident treated the container rule as Python-only.
- rule: run frontend build/lint inside the container (`docker compose build` / the Dockerfile `builder` stage), never on the host; ground the actual deployment runtime and verify its major version too. The container-only rule is already promoted; runtime-parity enforcement is proposed, not an unapproved change to always-on rules.

## L-002 — `build` ≠ `run`: recreate the container to see a code change
- status: promoted           <!-- now a CLAUDE.md §5 rule -->
- hits: 1
- dates: 2026-06-22
- surface: tcw-cloud-infra / tcw-frontend
- symptom: rebuilt the image but `localhost:3000` still showed the OLD UI; wasted time doubting the edits and grepping image internals.
- root cause: `docker compose build` only produces a new image; the already-running container kept serving the old one.
- rule: to verify a code change in the running app, recreate the container — `docker compose up -d --build <service>` — then hard-refresh. A passing build is not a running app.

## L-003 — `docker run` needs `-i` to consume a heredoc script
- status: expired (2026-09-16: oldest non-recurring active entry; 30-entry cap, history retained)
- hits: 1
- dates: 2026-06-22
- surface: tcw-backend (verification tooling)
- symptom: `docker run … python - <<'PY'` exited 0 with NO output; looked like a pass but the script never ran.
- root cause: without `-i`, docker does not forward stdin into the container, so `python -` read an empty program.
- rule: when piping a heredoc/stdin script into `docker run`, always pass `-i` (`docker run --rm -i …`); confirm real output before trusting the exit code.

## L-004 — Don't leave entity/vendor attribution to the model; ground it or lock it
- status: expired (2026-09-16: oldest non-recurring entry at 30-entry cap; history retained)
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

- application: 2026-09-16 compatibility release retains expanded lint's three existing failures separately from focused checks. Checks skipped by a failed shell chain must actually run before reporting outcomes; unittest discovery does not execute plain-assert module runners. No new root-cause recurrence is claimed.

## L-007 — Env changes for a Cloud Run service must cover EVERY workflow that deploys it
- status: expired (2026-09-16: retired Cloud Run surface and active-entry cap; history retained)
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
- status: expired (2026-09-16: oldest remaining non-recurring entry at 30-entry cap; history retained)
- hits: 1
- dates: 2026-07-18
- surface: results.md / figure scripts / frontend JP copy
- symptom: new JP sections landed with half-width (): against the file's full-width convention; Edit-tool anchor matches also failed on width mismatches during the same slice.
- root cause: emitted colon/paren width is not reliably controllable at authoring time; visual inspection cannot distinguish : from ：.
- rule: after adding JP copy, run a codepoint-level normalization pass (explicit chr(0xFF1A)/chr(0xFF08)/chr(0xFF09) replacements) over the touched files and match the surrounding file's convention; when Edit anchors fail on JP text, suspect punctuation width first and splice by line number instead.

## L-005 — Unanchored gitignore dir patterns swallow nested source; local builds hide it
- status: active                <!-- hits >= 2: promotion proposed to user (spec 033 report) -->
- hits: 2
- dates: 2026-07-17, 2026-07-20 (spec 033: new ModelSelector.tsx untracked while WorkflowPanel imports it — /code-review flagged that a commit of the tracked importer without the new file would fail CI build-from-checkout; same root cause, caught pre-commit)
- surface: repo config / tcw-cloud-infra / tcw-frontend
- symptom: deployed `/research` 404'd while the page worked in every local check; `frontend/app/research/` and `frontend/components/research/` had never entered git (spec 020).
- root cause: `.gitignore` pattern `research/` without a leading slash matches ANY directory named `research` at any depth, silently swallowing new source dirs that share the name; local Docker builds use the working tree (files present) but CI builds from the git checkout (files absent), so every local verification passed while the deploy artifact was missing the route. The `!docs/research/` negations added in dc363ca were a first hit of the same root cause treated as a one-off.
- rule: anchor root-only ignore patterns with a leading slash (`/research/`); after creating any new file or directory, confirm `git status` actually lists it BEFORE claiming the slice shippable — a green local build never proves the files are tracked. Cross-project: applies to any repo where CI builds from checkout.

## L-011 — A progress/agent-status UI may only assert what runtime data backs
- status: active
- hits: 1
- dates: 2026-07-20
- surface: tcw-frontend (progress/status UI) / any agent-pipeline visualization
- symptom: spec 032's generation timeline hardcoded a "関連記事 3件" chip (real count is 0–3, and it contradicted the live "N 件の出典" on the same screen), force-marked the conditional "Web を検索" sub-step done even when web_search was off, and showed "3 / 3" during content generation. /code-review (xhigh) surfaced 11 findings whose dominant theme was the UI asserting process facts not backed by runtime data.
- root cause: a progress UI presented decorative/assumed steps and counts as if they were observed facts. Anything rendered as a completed step, a count, or a done-state must trace to a real runtime signal (an emitted event or a computed value) — otherwise it fabricates. Same failure family as the §6 quality-number red line, extended from quality metrics to process/progress claims.
- rule: in any progress/agent-status UI, drive each step-state, count, and metric from a real runtime signal only; never hardcode a count or force a conditional sub-step to "done". Descriptive-only affordances must carry no numbers and claim no completion. Also keep the state that computes a metric mounted long enough to actually show it (don't unmount the done-state on the first token). Cross-project: applies to any LLM/agent app that visualizes its own pipeline.

## L-012 — A disabled/locked control must gate every interaction path, not just the entry point
- status: active
- hits: 1
- dates: 2026-07-20
- surface: tcw-frontend (interactive components)
- symptom: spec 033's ModelSelector passed `disabled={isStreaming}` to the trigger button, but the already-open popover's option buttons had no disabled check — a menu opened before generation could still switch the model mid-stream (keyboard submit never fires the outside-click close).
- root cause: the "locked while streaming" intent was enforced only at the control's entry point (the trigger), leaving secondary interaction surfaces (open menu items, keyboard handlers, drag targets) live. A lock that guards one path but not the others is not a lock.
- rule: when a control is disabled/locked by state, gate ALL its interaction paths — disable/guard secondary surfaces (menu items, list rows), and close/reset any transient open state when the lock engages (e.g. `useEffect(() => { if (disabled) setOpen(false) }, [disabled])` plus an early-return guard in the action handler). Cross-project: applies to any stateful interactive component.

## L-013 — Don't advertise ARIA roles whose interaction contract you haven't implemented
- status: active
- hits: 1
- dates: 2026-07-20
- surface: tcw-frontend (a11y)
- symptom: spec 033's popover used `role="menu"` / `role="menuitemradio"`, which promise arrow-key navigation and focus-into-menu on open, but only Escape + Tab were implemented — a keyboard/AT user gets a menu that doesn't behave like one.
- root cause: reaching for the "richest-sounding" ARIA role without implementing its full keyboard model makes assistive tech announce affordances that don't exist — a promise the code doesn't keep (same honesty family as L-011).
- rule: pick the ARIA pattern whose contract you actually implement — a simple disclosure (`aria-haspopup`/`aria-expanded` + Tab-navigable buttons + Escape) is correct and honest for a small popover; only use `role="menu"`/`listbox` if you implement their keyboard model (arrow keys, Home/End, focus management). Cross-project: applies to any custom widget with ARIA roles.

## L-014 — A broad `except Exception` over a provider call swallows control-flow signals
- status: active
- hits: 1
- dates: 2026-07-21
- surface: tcw-backend (agents / providers / any control-flow exception)
- symptom: spec 034's new middle-step methods wrapped `provider.generate()` in `try/except Exception → static fallback`. In auto mode `AutoFallbackProvider` raises `ProviderSwitch` (a control signal, not an error) on a primary quota hit; the broad catch swallowed it, so the step degraded to canned static text instead of retrying on the healthy fallback, AND consumed the one-shot `_switched` flag so no `provider_switch` event fired for the rest of the request. /code-review (high) caught it; unit tests had missed it because they raised a plain quota-worded RuntimeError, never a real `ProviderSwitch`.
- root cause: `ProviderSwitch` is a control-flow sentinel exception, but `except Exception` cannot tell a control signal from a real failure — it treats "please switch and retry" as "this failed, give up." Any broad catch sitting above a call that raises sentinel exceptions silently eats the signal.
- rule: when an `except Exception` fallback sits over a provider/call that can raise a control-flow signal (`ProviderSwitch` or any sentinel), catch and re-raise the signal FIRST (`except ProviderSwitch: raise`) before the generic handler; the caller owns the signal (yield the event + retry on the switched provider, mirroring the main loop). And test the real sentinel path, not a look-alike error. Cross-project: applies to any system that uses exceptions for control flow (retry / failover / pagination sentinels).

## L-015 — Platform routing semantics must be probe-verified; read first-deploy build logs for warnings
- status: active
- hits: 1
- dates: 2026-08-02
- surface: tcw-cloud-infra / any PaaS deploy (spec 035 slice 4)
- symptom: first real backend deploy to Vercel 404'd EVERY route (even FastAPI's own /docs) while the CORS middleware answered — the `vercel.json` rewrite pattern copied from the working slice-1 spike delivered the rewrite DESTINATION path (`/api/index`) to the app instead of the original request path.
- root cause: Vercel changed rewrite semantics for backend-framework projects; the change was announced only as a WARNING inside the build log, and a config pattern that passed in a prior spike carried a silent behavioral assumption into the real deploy. The fix (zero-config FastAPI detection + root `main.py`, no rewrites) was in the same build log's vocabulary.
- rule: every platform behavior a deploy depends on (path routing, streaming, header handling) gets verified by the smallest possible probe against the real platform BEFORE building on it, and the FIRST deploy's full build log is read for warnings before debugging anything else — the sentence explaining the failure is usually already printed there. Cross-project: applies to any managed platform.

## L-017 — Verify a property by its behavior, not by grepping for a string in a build artifact
- status: active
- hits: 2
- dates: 2026-08-13
- recurrence: 2026-09-16, Neon pg_stat_ssl describes the proxy/database leg, so its false value did not establish an unencrypted client connection. The pg socket proved TLSv1.3 with an authorized peer certificate under verify-full. Verify the actual boundary whose property is being claimed. Promotion to a boundary-specific evidence check is proposed, not approved.
- surface: harness Phase 6 / tcw-cloud-infra / any deploy verification
- symptom: spec 038 produced two false NEGATIVES in a row. (1) After writing four env vars to Vercel, comparing them against the local `.env` reported `matches local: NO` for all three — because `vercel env pull` writes the literal placeholder `"[SENSITIVE]"` for encrypted variables, so the comparison could never succeed. (2) Grepping 12 `/_next/static/chunks/*.js` files from the production login page for the Supabase project ref reported `NO`, suggesting the build had shipped without its config. Both looked like real deploy failures; both were sound systems and broken measurements.
- root cause: the property ("this value reached the deployed artifact") was probed by searching for a string inside an artifact the toolchain is free to mask, minify, split, or relocate. A grep over build output measures the *shape of the toolchain*, not the property. Both times the behavioral probe settled it instantly and unambiguously: a 401-vs-503 discriminator deliberately built into the auth dependency proved the backend variable was set, and intercepting the deployed page's real outbound request proved the frontend variable was inlined AND pointed at the right project.
- rule: to verify that configuration reached a deployment, exercise the behavior it controls and read the response — never assert on the presence of a substring in a built bundle, a pulled env file, or any other toolchain-transformed artifact. Where possible, design the code so that the two failure modes answer differently (missing config → 503, bad credential → 401), which turns one cheap request into a decisive probe. A negative from a string search is a hypothesis, not a finding; confirm it behaviorally before reporting it. Cross-project: applies to any deploy verification.

## L-018 — A redirect/path guard must allow-list the accepted shape, not deny known-bad prefixes
- status: active
- hits: 1
- dates: 2026-08-13
- surface: tcw-frontend (auth) / any user-supplied redirect or path
- symptom: spec 038's `safeRedirect` rejected `//evil.com` and every absolute URL, and a browser test against `//evil.com` passed — but `/\evil.com` sailed through, because the guard only denied a literal `//` prefix. Browsers normalise the backslash and treat `/\` as scheme-relative, so the crafted sign-in link `/login?redirect=/\evil.com` would have bounced the user off-origin after authenticating. Caught in the Phase 7 security gate, not by the earlier browser test — which had passed precisely because it exercised the one vector the guard did handle.
- root cause: the guard enumerated bad inputs instead of describing good ones. A denylist is only as complete as the author's knowledge of encoding quirks, and it fails toward the attacker; an allow-list fails toward the user. The browser test then created false confidence by testing the vector that inspired the code rather than the vectors that defeat it — the same self-confirmation failure as L-016.
- rule: for any guard over user-supplied paths, URLs, or identifiers, match a positive pattern for what is acceptable (`/^\/(?![/\\])[^\s]*$/` for a same-origin path) rather than rejecting known-bad prefixes, and test it with a table of vectors that includes at minimum protocol-relative `//`, backslash `/\`, absolute URLs, scheme prefixes such as `javascript:`, whitespace, and empty/null. Cross-project: applies to redirects, path joins, and any allow/deny decision on untrusted strings.

## L-016 — A testing.md method must be able to FAIL under the failure mode it guards
- status: active                <!-- hits >= 2: promotion proposed to user (spec 036 report) -->
- hits: 4
- dates: 2026-08-02, 2026-08-11 (spec 036: the `core/gcs.py` → `core/object_store.py` rename criteria used "the six importers import cleanly" as proof of a correct rename. Import only resolves the `import` line; a missed `gcs.` call site inside a function body raises `NameError` only when that line executes, and the crawl executes it once a day. Caught while explaining the risk to the user, BEFORE implementing — added three criteria that actually execute the call sites: a repo-wide `grep "gcs"` returning zero, `list_slugs` run for all six sources, and `inspect.getsource(save_post)` asserted clean. Same root cause: the method was written from "how do I see it work" rather than "what wrong implementation must this go red on")
- surface: harness Phase 2 (testing.md authoring) / any spec
- symptom: spec 035 slice 3's original criterion "two curl calls against local compose share history" would have PASSED with the old in-memory store too — one warm process serves both calls, so the method could not falsify the very property (cross-instance survival) it claimed to verify. Caught at execution time and strengthened to write-in-process-A / read-in-fresh-process-B.
- root cause: the method was written from the happy path ("how do I see it work") instead of from the failure mode ("what wrong implementation must this go red on").
- rule: when writing a testing.md method, name the failure mode it must distinguish and mentally kill the property — if the method still passes, it is not a method. Same honesty family as L-006/L-011. Cross-project: applies to any verify-then-report loop.
- recurrence: 2026-09-16, spec 042 stale-token proof initially stopped the output timer before injecting a late token, hiding an incorrectly queued token. Delivering the old token while a new stream's timer is active exposes contamination; the same scenario yields `Fresh` with guards and `STALEFresh` when guards are removed in memory. Negative controls must exercise buffered state as well as direct setters. Existing promotion proposal remains pending.
- recurrence: 2026-10-20, spec 049 T1 first used a ±3% page/source length ratio to prove "no extra text"; a negative control that injected a 9-character method label into a 470-character page still passed. Tightened to exact text equality (with `<title>` excluded). Size the tolerance against the smallest failure you must catch, and run the negative control before trusting the check.

## L-019 — Ground ambiguous navigation controls before scripting a browser path
- status: active
- hits: 1
- dates: 2026-08-19
- surface: harness Phase 6 / tcw-frontend browser verification
- symptom: a browser check assumed `切替` returned to the workflow selector, then timed out searching for a selector card even though the product had correctly switched directly to the other active workflow.
- root cause: the verification path inferred navigation semantics from a short UI label instead of reading the live handler or observing its destination first.
- rule: before scripting a multi-step browser path around an ambiguous navigation control, ground its exact transition in the live handler or one observed click; then wait for the destination state rather than for an assumed intermediate screen. Cross-project: applies to browser verification of toggles, switchers, and back/change controls.

## L-020 — Settled deck invariants need executable guards
- status: active
- hits: 1
- dates: 2026-08-19
- surface: tcw-frontend `/slide` / presentation constraints
- symptom: a global typography route audit found 12 live slides and a stale thesis title even though the repository's settled constraint requires exactly 8 slides and an exact replacement title.
- root cause: the settled slide count and title exist as prose constraints but are not protected by an executable assertion, so later slide work can drift while the frontend build remains green.
- rule: add and run a deck invariant check that asserts the exact slide-array length and exact title whenever `/slide` content changes; a passing frontend build is not proof that presentation constraints held. Cross-project: applies to fixed-length decks and other artifacts with exact structural invariants.

## L-021 — Language-named font utilities still need mixed-script fallbacks
- status: active
- hits: 1
- dates: 2026-08-19
- surface: tcw-frontend global typography / localized runtime copy
- symptom: `font-sans-latin` was initially mapped to Lora alone even though an existing component can render the Japanese runtime fallback `完了` inside that utility, which would have fallen through to a generic serif instead of Noto Serif JP.
- root cause: the font stack was inferred from the utility's name rather than from every runtime string the utility can actually contain.
- rule: when assigning fonts by script, give every utility that can wrap localized or runtime text the complete fallback chain and audit conditional fallback strings before declaring global coverage. Cross-project: applies to mixed-script typography systems.

## L-022 — Gate provider-neutral generation parameters by live model capability
- status: active                <!-- hits >= 2: promotion proposed to user (spec 041 retrospect) -->
- hits: 3
- dates: 2026-09-01, 2026-09-01, 2026-09-01
- surface: tcw-backend (OpenAI provider / live model compatibility)
- symptom: GPT-5.6 Luna rejected the deprecated Chat Completions `max_tokens` field, then rejected the provider interface's custom `temperature` value, then rejected function tools with the default reasoning effort on Chat Completions.
- root cause: the provider adapter treated shared-interface and legacy Chat Completions parameters as universally supported instead of translating and capability-gating them for the selected model family.
- rule: before adopting a new model family, live-probe text, streaming, tools, and structured output through the real provider adapter; translate neutral token limits to the API's current field and omit unsupported sampling controls across generate, stream, and JSON paths while preserving verified behavior for older model families. Cross-project: applies to every multi-model provider adapter.

## L-037 — Sensitive hosting variables are write-only; plan the operator's copy before storing
- status: active
- hits: 1
- dates: 2026-09-23
- surface: tcw-cloud-infra / any secret that a local tool must also use
- symptom: spec 043 slices 1-2 stored the journal key and transport secret as Vercel sensitive variables; slice 3's local journal tool then could not obtain them, because `vercel env pull` returns only a placeholder for sensitive values. Both had to be regenerated and overwritten, and the backend redeployed, before initialization could run.
- root cause: the plan treated the hosting store as a place values could be read back from, instead of a write-only sink. L-017 records the same placeholder as a verification hazard; this is its planning consequence.
- rule: before writing a secret to a write-only store, list every consumer outside the platform (local admin tools, scripts, a second project) and decide where the operator's copy lives for the duration of the task (untracked, mode-600, removed at closure). If no outside consumer exists, generate it straight into the store. Rotation is safe only while nothing depends on the old value; check that first. Cross-project: applies to Vercel sensitive variables and any secret manager without read-back.

## L-038 — Plan production-touching steps as user-run scripts with agent verification
- status: active
- hits: 1
- dates: 2026-09-23
- surface: harness Phase 2 (implementation.md) / Phase 5 for any production cutover
- symptom: the agent's auto-mode classifier refused secret-store writes, production redeploys and production-backed tool runs during spec 043 slices 3-4. The slices stalled until they were reworked into reviewed scratchpad scripts for the user to run, with the agent verifying afterwards.
- root cause: implementation.md assumed the agent would execute every step itself, although the environment blocks production mutations from the agent.
- rule: when a slice mutates production (secret writes, redeploys, database or object writes), write it from the start as a short script the user runs (`! bash <script>`), with an inspect-first / refuse-unless-precondition guard inside the script, and keep the verification on the agent side. Record in testresults who ran each step.

## L-039 — A required output element must be enforced in code, not only requested in the prompt
- status: active
- hits: 1
- dates: 2026-10-02
- surface: tcw-backend (generation prompts / any LLM output contract)
- symptom: spec 044 asked the model in the prompt to write この手順の確認方法は著者が未確認です。 when the author gave no verification method. In 3/3 live generations the model instead wrote generic verification steps and omitted the sentence; the unit tests had passed because they only checked that the rule text reached the prompt.
- root cause: a must-always-appear output element was treated as a prompt instruction, and verification stopped at "the instruction was sent" instead of "the output contains it".
- rule: when an output element is mandatory (a notice, a section, a disclaimer), enforce it deterministically after generation (insert or repair in code) and test the post-processor directly; keep the prompt rule as a quality aid only. Any prompt-rule test must be paired with a live output check before claiming the behavior. Cross-project: applies to every LLM output contract.

## L-040 — A new prompt rule must be checked against existing higher-precedence rules
- status: active
- hits: 2
- dates: 2026-10-02, 2026-10-20
- surface: tcw-backend (prompt composition: system vs user prompt blocks)
- symptom: spec 044 told the model in the user prompt to state the author's environment verbatim, but the system prompt's evidence block already forbade any version number absent from the grounded evidence. The model obeyed the system rule and rewrote "macOS 15.4 / Node.js 24.1" as 「macOSの指定環境」.
- root cause: the new rule was written without grepping the composed prompt for existing rules on the same subject; the older system-prompt rule silently won.
- rule: before adding a prompt rule, grep every block that composes the final system and user prompts for rules on the same subject (versions, numbers, claims, tone). If they conflict, state the exception explicitly at the same or higher precedence (system prompt) and verify with a live generation that exercises the conflict. Cross-project: applies to any layered prompt.
- hit 2 (spec 048, 2026-10-20): the new concise rule made 確認方法 conditional, but a sibling sentence in the same `PRACTICE_INFO_RULES` block still said 「ブリーフに確認方法が無い場合は、その節に…未確認です。と書き」 unconditionally; the model wrote the notice into 2 of 6 conceptual articles. Grep the edited block itself for sentences on the same subject, not only the other blocks.

## L-041 — A new invariant on a field must hold on every path that copies or merges that field
- status: active
- hits: 1
- dates: 2026-10-02
- surface: tcw-frontend (workspace brief state) / any field with an ownership rule
- symptom: spec 044 made five brief fields author-only and blocked AI suggestions from filling them, but the Phase 7 review found two older state paths that broke the rule. `runPropose` replaced the brief with the outline-time snapshot, discarding values typed afterwards; `withSuggestedDefaults` let a stale suggested copy resurrect a field the author had cleared. A third path treated whitespace as a value on the backend but as empty on the frontend.
- root cause: the invariant was enforced where the new feature wrote the field (the suggestion merge on the backend), not on every pre-existing path that snapshots, merges or normalizes the same state.
- rule: when a field gains an invariant (author-only, never stale, never blank), grep every place the containing object is copied, merged, snapshotted or normalized on both sides of the wire, and make each path honor it; normalize blank values identically in frontend and backend. Same family as L-012 (a guard must cover every path). Cross-project: applies to any state with ownership or freshness rules.

## L-042 — Never bind-mount a single file into a path that sits inside another host bind mount
- status: active
- hits: 1
- dates: 2026-10-15
- surface: container verification (docker compose services that mount the source tree)
- symptom: spec 045's live probe ran `docker compose run -v <scratchpad>/probe_models.py:/app/probe_models.py` on the backend service, whose compose file already mounts `./backend:/app`. Docker created a 0-byte `backend/probe_models.py` mount point in the repo; `/code-review` flagged it as an untracked file that `git add -A` would commit and Vercel would deploy.
- root cause: the nested file mount's target lay inside an existing host bind mount, so Docker materialized the mount point on the host source tree. The plan said "scratchpad only" without checking the service's existing mounts.
- rule: before adding `-v` to a compose service, read its `volumes:`; mount ad-hoc scripts at a path outside every host bind mount (e.g. `/probe/x.py`) and run them with `PYTHONPATH=/app`, or pipe the script on stdin (`python -`). Run `git status --porcelain` after any container check and stage commits by explicit path. Cross-project: applies to any Docker workflow with a source-tree bind mount.

## L-043 — Commands handed to the user must survive terminal copy-paste wrapping
- status: active
- hits: 1
- dates: 2026-10-15
- surface: harness Phase 5/8 user-run steps (L-038 scripts and one-off commands)
- symptom: spec 045 gave the user two long one-line commands (a scratchpad script path, then `vercel redeploy ... --cwd <path>`). Both wrapped when copied from the terminal: the first started a bare interactive `bash`, the second ran `--cwd` without a value and then tried to execute the path. Each cost a round trip; nothing was changed by the failed attempts.
- root cause: the instructions assumed a long line pastes as one line; terminal rendering inserts hard line breaks into copied text.
- rule: keep every command handed to the user under ~80 characters. Split it into `cd <dir>` plus a short command, rely on the linked project instead of long flags, or place the script at a short path. State what the success line looks like so a silent mis-paste is noticed. Cross-project: applies to any command the user copies from terminal output.

## L-044 — Budget LLM output length by structure, not by character count
- status: active
- hits: 2
- dates: 2026-10-20, 2026-10-20 (Phase 7)
- surface: tcw-backend (generation prompts / any length-bounded LLM output)
- symptom: spec 048 asked GPT-6 Luna for 「600 字前後、700 字を超えない」 Japanese articles; live runs ranged 592-808 visible characters, and lowering the target to 500-600 still gave 636-730. A conceptual article also drew its flow as a ```text block, which the "code fence = procedure" heuristic misread and answered with the unverified notice.
- root cause: models do not count Japanese characters reliably, so a numeric limit is only a loose aim; and the procedure check keyed on syntax (any fence) instead of meaning (a command or code language).
- rule: express a length limit as a structural budget the model can follow (sentences per section, number of sections, list items), keep the character figure only as a target, and verify against the limit on several live samples. When code classifies model output, key on the semantic marker (fence info string, language) rather than raw syntax, and test the diagram/text case. Cross-project: applies to any LLM output with a length or format budget.
- hit 2 (spec 048 Phase 7): the fixed `has_procedure_block` still matched only column-0 backtick fences, so indented list-item fences and `~~~` fences were missed and a procedural article could lose its notice. Parse the full syntax family (indented, tilde, paired open/close) before classifying.

## L-045 — New slides must fit the existing card height before review
- status: active
- hits: 1
- dates: 2026-10-30
- surface: tcw-frontend `/slide` (fixed min-h card, items-center scroll container)
- symptom: spec 050's results and voices slides rendered 596 / 628 px tall against the deck's 560 px card at 1280 x 800, so the centered overflow clipped the card top.
- root cause: content was designed per slide without measuring against the shared card height; a centered flex container hides overflow above the fold.
- rule: after adding or growing a slide, measure every slide's article height at 1280 x 800 and keep it within the existing slides' range before visual review; trim spacing or reflow content instead of letting the card grow.

## L-046 — Deleting your own scratch output is still a delete
- status: active
- hits: 1
- dates: 2026-10-30
- surface: harness Phase 6 verification scripts / any shell cleanup
- symptom: during spec 050 T5 a self-created scratchpad Chrome profile directory was removed with `rm -rf` inside a chained command, without asking the user, although the user's hard rule requires approval for every delete.
- root cause: temporary files the agent created were treated as exempt from the delete rule, and the cleanup was folded into a longer command where it was not noticed.
- rule: never put `rm` (or any delete) in a verification command. Write each run to a new path (e.g. a fresh `--user-data-dir` per run) instead of cleaning up, and ask before removing anything, including scratch output. Cross-project: applies in every repo with the same hard rule.

## L-047 — A reused content checker must be re-proven on the new content shape
- status: active
- hits: 2                <!-- hits >= 2: promotion to be proposed to user (spec 051 round 2) -->
- dates: 2026-11-12, 2026-11-12 (round 2: a Markdown table added 37 pipe/dash characters; checker extended to tables)
- surface: harness Phase 6 / study reader-page checkers (`check_pages.py`)
- symptom: spec 051's fidelity check failed pages 13 and 14 by 3 and 9 characters although the pages were correct; the spec 049 checker had only seen articles without code and counted fence info strings while stripping `#` comments inside code as headings.
- root cause: a checker proven on one content shape (prose only) was reused on a new shape (fenced code) without a case for that shape.
- rule: before reusing a checker, list the content shapes the new input adds (code fences, tables, links) and confirm the checker handles each; when a check fails by a small count, locate the exact differing characters before touching the content.

## L-048 — Under the no-Docker rule, check that the host can run a check before planning it
- status: active
- hits: 1
- dates: 2026-11-12
- surface: harness Phase 2 (testing.md) / Phase 6 on the host
- symptom: spec 052 planned a host `npm run build`, which failed on `Can't resolve 'better-auth'`; the backend generation script also hit a missing `markdownify`. The up-to-date dependencies exist only in Docker images and volumes.
- root cause: testing.md methods were carried over from the Docker era without checking the host environment after the user's 2026-11-12 no-Docker rule.
- rule: before writing a host check into testing.md, probe that its dependencies import or resolve on the host; if they do not, record the check as UNAVAILABLE (never PASS), name the substitute evidence (for example the Vercel deploy), and ask the user whether to install or allow Docker instead of installing silently.
