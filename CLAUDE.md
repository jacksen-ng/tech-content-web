# CLAUDE.md

Thin context guide for `tech-content-web`. This file holds only the **always-on hard rules** and a **routing table**. Detailed domain context lives in on-demand skills under `.claude/skills/` (progressive disclosure — loaded only when a task hits that surface, keeping this file small as the project grows).

**Start every development task with the `/harness` command** — it runs the `harness-engineering` docs-driven closed loop (recall → intake → decompose/grill → five-doc spec gate → dispatch → ground → implement → verify → gate → scoped approvals → retrospect) and routes to the right domain skill(s). (The skill also auto-triggers as a backstop if a task starts without `/harness`.)

---

## Routing table — where the detail lives

| Task surface | Load skill |
|---|---|
| Any non-trivial feature / change / multi-step task (entry point) | **harness-engineering** |
| UI, chat workspace, Markdown editor, streaming render, onboarding, `frontend/**` | **tcw-frontend** |
| UI polish, motion / animation work (design bar, codebase audit → `plans/`, strict motion review, Apple-style fluid UI, effect naming) | **emil-design-eng**, improve-animations, review-animations, apple-design, animation-vocabulary |
| FastAPI routes, the 5-agent loop, provider abstraction, tools/gating, grounding gate, `backend/agents`,`backend/api`,`backend/chat` | **tcw-backend** |
| Vercel projects, deploys, Vercel Cron, CORS, R2 object storage, Upstash sessions, env vars, `backend/vercel.json`, `scripts/` | **tcw-cloud-infra** |
| Data sources, crawler, R2 raw layout, analyzer / `BlogFeatures`, 3-axis quality construct | **tcw-data-knowledge** |
| Relational persistence (deferred — load only when DB work is actually requested) | **tcw-db** |
| Qiita likes-variance research sub-project — **local-only, phase-gated, never deployed**, `qiita-ai-coding-analysis/**` | self-contained — see its `README.md` (no skill) |

Reuse existing skills for the gate phase: `/code-review`, `/security-review`, `/verify`, `/run`, `/git-commit`, `/vibe-coding`.

Reference docs (deeper than the skills): `docs/backend-structure.md`, `docs/api-chat-plan.md`, `docs/agent-grounding-style-plan.md`, `docs/research-informed-improvement-roadmap.md` (phased product plan — Phase 0/1 shipped as specs 010/011), `docs/research/related-work.md` (Japanese related-work review — the thesis positioning argument; feeds the `/research` page, specs 016/017/021).

`qiita-ai-coding-analysis/` is a **local-only** research sub-project (replicates the advisor's Qiita likes-variance hierarchical regression in the AI-coding niche; runs in Docker, statsmodels-fixed, phase-gated — stop and report after each phase). It is **not a deploy target** — no CI `paths` filter matches it, so keep it that way — and its `data/` (raw Qiita text + derived `features.csv` / `sample_frame.json`) **stays local, never committed**. Its written *findings* (`reports/results.md`) feed the backend content prompts as qualitative, number-free Japanese text only (see §8); **no code or data from the sub-project is imported** (spec 001).

---

## 1. What this repo is (one paragraph)

`tech-content-web` is a web-based chatbot that helps technical writers produce higher-engagement AI-coding articles in a deliberately narrow domain. It runs its own scraping, analysis, and orchestration backend. The sibling repo `tech-content-analysis` is **independent** and out of scope. The immediate goal is a **deployable demo** the author's thesis advisor and seminar juniors can try in a browser — UX polish beats feature breadth. North star: "professor opens the URL and gets it within 30 seconds." (Current shape: backend FastAPI + SSE chat live on Vercel, with the corpus in Cloudflare R2 and sessions in Upstash Redis; frontend has a public marketing homepage at `/`, a thesis-positioning research page at `/research` (8 numbered sections in thesis-presentation order: hero title 「AIコーディング分野における階層的重回帰を用いた要因分析と執筆支援システム」 → background+goals → related work incl. references → positioning with an 既存研究-vs-本研究 comparison table → study design with sampling/method rows → results with key regression stats (R², β) → writing-support system → future plans; bold enlarged body type throughout; every number traced to the fixed local study `qiita-ai-coding-analysis/reports/results.md` — specs 024/025), a presentation deck at `/slide` (15 slides with the short title 「AIコーディング記事のコミュニティ反応分析と執筆支援」 and three study 2 evaluation slides; a user-approved exception to the 8-slide deck rule in AGENTS.md, spec 050), and the two-column guided-writing workspace at `/workspace` (spec 022) — a Markdown editor, a GPT-6 Luna / Claude Sonnet 5.5 model **picker menu** (click opens a menu to choose the model, replacing the old one-click toggle; spec 033), and, during draft/rewrite generation, a live agent-pipeline **progress timeline** shown in the preview (Main 準備 → Knowledge 根拠収集 → Content 生成, driven by new `phase` SSE events with real output counts) that disappears into the finished article the moment the first token arrives (spec 032). The guided-writing middle steps (existing-content analysis, new-content outline + writing suggestions) are real LLM calls that review the draft/brief through reusable-practice dimensions — runtime environment, tool/model version, verification date, expected-vs-actual, limitations — with the old static templates kept only as an error fallback; a code-level guard drops any forbidden quality/engagement number back to the number-free static text, and the generation prompts are reader-problem / reusability framed rather than popularity framed (spec 034). `/workspace` is the only surface behind a sign-in: a Better Auth magic-link page at `/login` plus `/auth/callback` (identity and sessions in Neon Postgres, mail via Resend), with the same-origin `/api/chat/stream` bridge minting a short-lived ES256 JWT that the backend verifies against the frontend's JWKS, and every accepted request counted against a global daily fuse in Upstash — the public pages stay open (specs 038/042/043; production switched on 2026-09-23 and Supabase is kept only as the rollback target); details in tcw-frontend / tcw-backend / tcw-cloud-infra.)

Current guided-writing workflow:
- **Improve existing content**: user pastes an existing draft; once the required brief fields are present the AI runs a real LLM analysis of the pasted text against reusable-practice dimensions (what a reader needs to reproduce it), proposes improvements, generates an improved Markdown version, and leaves the user in the editor for apply / regenerate / manual editing (spec 034 made the analysis a real LLM call; static template is the error fallback).
- **Generate new content**: user starts from either a clear idea or fragmented notes. The UI first collects or suggests a structured brief (`content_type`, topic, target readers, purpose, tools, problem, solution; `reader_outcome` is inferred by the backend and hidden from the form), then generates a real-LLM outline proposal shaped by `content_type` plus writing suggestions (one combined call, static templates as fallback; spec 034), and only after user confirmation generates the full Markdown article.
- The first screen for new content must NOT collapse back to a single free-form prompt. It needs guided template questions and GPT-assisted brief suggestions so beginners can move from vague notes to a defensible article structure.
- **Internal prompts stay hidden**: button-driven workflow actions may send structured prompt text to the backend, but that text must not render as a user chat bubble. Show only user-facing Japanese action states such as `AI がブリーフ候補を作成中…`, `AI が構成案を作成中…`, `AI が内容を分析中…`, `記事を生成中…`, or `指示を反映して再生成中…`. Do not use implementation wording such as "feed", "prompt", or "GPT に送信" in the UI.

---

## 2. Domain specialization (HARD constraint — always on)

This repo specializes in **one vertical**:
- **AI coding** — using LLMs as coding assistants (Claude Code, Cursor, Copilot, Codex, etc.)
- **Vibe coding** — building software primarily through natural-language interaction with an AI
- **Harness engineering** — scaffolding, eval frameworks, and agent loops around LLMs

If a request, prompt, or dataset extension drifts outside this vertical, **flag it before implementing**. Specialization is the thesis defense; widening scope undermines it.

---

## 3. Target users (informs every UX decision)

| User | Checking for | Implication |
|---|---|---|
| Thesis advisor | A defensible research contribution | Demo must surface the *why* — the multi-dimensional quality construct, not just "AI writes article" |
| Seminar juniors | Whether it's useful for their own AI-coding writing | Onboarding < 1 minute; output must feel concretely better than plain ChatGPT |
| The author (dogfood) | Content they'd actually publish | Respect author voice; don't flatten into generic LLM prose |

No API-key prompts, no "configure your data sources" screens in v1. Sane defaults; type a topic, get useful output.

**Sign-in is scoped to the generation surface only (spec 038).** The public pages — `/`, `/research`, `/slide`, `/library` — stay open to anyone with the URL, which is what keeps the "professor opens the URL and gets it within 30 seconds" north star intact. Only `/workspace` requires a magic-link sign-in (Better Auth since spec 043), because it is the one surface that spends the author's own OpenAI / Anthropic keys. Signup is open: anyone with a working inbox can sign in, and spend is bounded by a global daily fuse rather than by an invite list. Do not extend the wall to any public page without reopening this decision.

---

## 4. Coding conventions (non-negotiable — always on)

- **No inline comments** in generated code. Module/function docstrings are fine and encouraged. (Exception: long module docstrings recording threshold derivations in quality code are intentional — preserve them.)
- **Propose options before implementing.** For any decision with more than one defensible answer, list 2–3 options with tradeoffs and wait.
- **Preserve existing architecture.** Don't refactor adjacent code while implementing a feature — propose refactors separately.
- **Prefer subtractive UI polish.** Use one primary outer surface per task area. Keep decorative labels or supporting microcopy only when they add information the heading does not; do not create hierarchy through repeated cards, floating containers, or redundant text.
- **Style**: snake_case (Python) / camelCase (TS), f-strings only (no `.format()`/`%`), 4-space Python / 2-space TS indent.
- **Prompts**: user-facing system prompts stay **Japanese**; code identifiers and docstrings stay English. No emoji anywhere — use lucide-react for generic UI icons. Brand / provider icons are allowed only when they identify that provider directly, stay visually subordinate to this app's own UI, and pass dependency provenance + brand-usage checks first.
- **Demo-readiness is the v1 north star** — when trading elegance vs ships-sooner-and-feels-good, pick the latter.

---

## 5. Approval gates (always on)

- **Any git operation** (commit, push, merge, rebase, reset, branch switch) requires explicit approval, but the user may grant **scoped advance approval** for named Git actions in the current task. For example, `可以直接 commit 和 push` authorizes both actions when the work is ready; execute them without asking again. The approval covers only the named actions required for the current task and does not carry to future tasks or unnamed Git actions.
- **Any delete / overwrite** (`rm`, removing files/dirs, `git branch -D`, discarding changes) requires explicit approval first.
- Delete / overwrite approval remains per-action. Git approval follows the scoped rule above.
- Run analyzers / one-shot scripts / **lint and build** tooling inside containers (`docker run --rm` / `docker compose`), never on the host. This covers **frontend `npm run build` / `npm run lint`** too — the host `node_modules` is the wrong arch vs the linux deploy image, so a host build proves nothing about deploy — as well as Python tooling (never host pip / global installs).
- **`build` ≠ `run`.** `docker compose build` only produces a new image; it does NOT restart an already-running container. To actually SEE a code change in the running app, recreate the container: `docker compose up -d --build <service>`, then hard-refresh the browser. A passing build is not a running app.
- **Docs-driven spec gate.** No development work starts before its `docs/specs/<NNN>-<slug>/` doc set exists and is approved (harness-engineering Phase 2). Five docs, mandatory; `design.md` only when UI/UX is touched. Docs are written in English.
- **Dependency provenance.** Never add or install a package without grounding it against the live registry first (exists · official, not a look-alike · sane legitimacy signals) — see `/coding-standards` §4. Installing is an explicit-approval action.
- **Gate availability is not a pass.** Before claiming `/code-review` or `/security-review` passed, verify the gate is actually callable in the current tool surface. If unavailable, record the gap, run focused local checks, and report the gate as unavailable rather than passed.
- **Audit findings must be scoped.** When adding or changing a dependency, run the available scanner/audit and distinguish vulnerabilities introduced by the new dependency from pre-existing advisories. Do not silently bury existing high/moderate findings; record them as residual risk or open a separate fix task.

---

## 6. Never invent quality numbers (always on)

Every numerical claim rendered in any quality/critique surface MUST trace to a computed dataclass from this repo's `analyzer/` (e.g. `BlogFeatures`). If a needed metric doesn't exist yet, **raise it as a gap — do not fabricate**. Sole carve-out: `FactItem.availability` is LLM-judged and must always render with its `availability_confidence` + `source_url`. Detail in tcw-data-knowledge.

---

## 7. Sibling repo boundary (always on)

`tech-content-analysis` is independent. Do not import from it, call into it, or assume it exposes anything. Build whatever this repo needs **here**, even if it overlaps. Convergence is a future decision, not a current assumption.

---

## 8. Open decisions — do NOT decide unilaterally

For these, propose 2–3 options with tradeoffs and wait for direction:

1. **Performance-Prediction thesis position** — case A (drop Performance from the quality definition, keep as post-hoc validation only) vs case B (keep as a third axis with explicit "prediction not measurement" framing). UI implications differ — don't render assuming either is settled.
2. **Audience-Fit target** — currently self-declared `UserProfile.level` from onboarding. The thesis acknowledges it should eventually be "implied audience extracted from the article's opening." Self-declared is fine for v1; flag if implementing the extracted version.

Note: `docs/research-informed-improvement-roadmap.md` proposes a product position bearing on (1) — no engagement-optimization UI; likes treated as an observational response variable, not a quality or prediction target. Treat this as a proposed direction pending explicit confirmation to close §8.1, not a unilateral decision.

**Current model baseline (spec 045, superseding spec 041):** the online OpenAI default is the exact
model id `gpt-6-luna`, selected explicitly through `OPENAI_MODEL` in production; the Claude default is
`claude-sonnet-5-5` (code default, `ANTHROPIC_MODEL` unset in production). The OpenAI provider remains
on Chat Completions: neutral token limits map to `max_completion_tokens`, GPT-5.6 / GPT-6 calls omit
custom `temperature`, and only GPT-5.6 / GPT-6 requests that expose function tools send
`reasoning_effort=none`. The Anthropic provider never sends `temperature`, `thinking`, or a forced
`tool_choice` (Sonnet 5.5 rejects non-default sampling, `thinking: disabled`, and forced `tool_choice`). Keep API keys in local/hosting secrets only; never write or print them.

Settled decisions (6 locked data sources, daily 23:00 UTC crawl, FastAPI + SSE, CriticalAgent deferred, KnowledgeAgent + Grounding Gate, StyleAgent sidecars, multi-provider abstraction, AI-proposed guided writing flow with brief suggestions and outline confirmation, silent internal prompts with action-specific loading states, Qiita-study engagement levers wired into the content prompts as prompt-only, number-free, associational Japanese editorial heuristics with **no visible engagement-scoring surface** — rendering one reopens §8.1, tool-facts guardrail — always-on authoritative tool→vendor table injected into the generation / advice / conversational prompts, each fact with `source_url` + `verified_at`, fresher grounded evidence wins on conflict (spec 010), draft generation always grounds factual claims from corpus regardless of `web_search`, with live web (Serper) only when `web_search=true` (spec 011, roadmap Phase 1), Vercel deploy via the Git integration with Vercel Cron for the daily crawl, Cloudflare R2 for the corpus, Upstash Redis for sessions (spec 035 — it superseded the earlier Cloud Run deploy, per-target GitHub Actions workflow split and SA-key CI; spec 036 removed the residue), CORS lockdown, **magic-link** auth with open signup gating `/workspace` only — Better Auth + Neon Postgres + Resend in production since 2026-09-23 (specs 042/043), the backend accepting only ES256 bridge JWTs with fixed issuer/audience and at most 60-second lifetime plus the server-only bridge secret, and Supabase (spec 038) retained solely as the rollback target selected by removing `AUTH_MODE`, and a **global daily request fuse** in Upstash bounds spend and **fails closed** (503) when the counter store is unreachable, with a per-user cap coded but disabled at `RATE_LIMIT_DAILY_PER_USER=0` (spec 038)) are documented in their respective skills and in git history — don't reopen them without cause.

---

## 9. When in doubt

Ask. The thesis decisions (§8) and the sibling-repo boundary (§7) are where wrong calls compound fastest. Treat the domain specialization (§2) and the locked data sources (tcw-data-knowledge) as hard constraints.
