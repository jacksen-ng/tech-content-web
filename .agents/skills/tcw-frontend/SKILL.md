---
name: tcw-frontend
description: Frontend domain context for tech-content-web. Load when working on UI, the chat workspace, the Markdown editor, streaming render, onboarding, the provider selector, or anything under frontend/. Covers the Next.js 16 / React 19 / Tailwind v4 stack, the two-column layout, SSE event mirroring, and the locked v1 UX decisions.
---

# tcw-frontend

## Authentication migration preparation (spec 042)

Better Auth is live in production since 2026-09-23 (spec 043). `AUTH_MODE` selects legacy Supabase or new server Cookie auth. Ground `lib/auth-session.ts`, `lib/server/auth-*.ts`, explicit `app/api/auth/*` routes and `app/api/chat/stream/route.ts`; no generic auth catch-all is exposed. Magic-link confirmation uses a fragment cleared before an explicit POST. Only `/workspace` requires login. The mounted editor freezes its owner, aborts generation on auth loss/account change and preserves copy/save. New storage is account-scoped; legacy import/export is explicit and never deletes old keys. See spec 042 testresults for unverified browser/recovery cases, not just a passing build.

> **Snapshot — verify before trusting.** Component/hook paths below are point-in-time. Per harness-engineering Phase 3.5, Read the live file before editing or citing it; if it has drifted, the code wins — update this skill.
> **Ground-truth anchors:** page `frontend/app/page.tsx` (+ `layout.tsx`, `globals.css`, `app/library/`, `app/style-guide/`) · components `frontend/components/{intent,output,onboarding,shell,ui,critique,library,style-guide}/` · hooks `frontend/hooks/{useChatStream,useStickyAutoscroll,useStageMachine}.ts` · lib `frontend/lib/{api,sse,types}.ts`. (Note: a `components/critique/` dir already exists even though CriticalAgent is deferred — verify its wiring before assuming the critique feature is live.)

## Stack (locked)
Next.js 16 + React 19 + TypeScript 5 + Tailwind v4. The Library page is a **client component** (avoids the docker-compose dual-container SSR URL problem). The workspace page streams via `useChatStream`. Both scrollers use `useStickyAutoscroll`, which pins to the bottom during streaming unless the user manually scrolls up.

## Page shape (`frontend/app/page.tsx`)
Two columns:
- **Left — IntentColumn**: conversation, token-by-token assistant turns, inline source pills, the propose chip. A single 「送信」 button. An inline **LLM provider selector** — collapsed to a single `GPT` option (provider `openai`, the v1 default) — sits above the textarea.
- **Right — OutputColumn / OutputEditor**: an editable Markdown editor with **Edit / Preview tabs**. This is the canonical draft buffer — the user can type any time, and assistant-generated articles stream into the same buffer.

`useStageMachine` tracks the `Gather → Intent → Draft` breadcrumb in the left-panel header.

## Locked UX decisions
- **Single 「送信」 button.** The old 「生成」 button was removed. Typing starts a dialogue; when intent converges the assistant calls `propose_article_generation`, which surfaces as a confirmation chip below the assistant message: 「完成記事を生成しますか？」 with はい / いいえ. はい streams the full Markdown article into the right column.
- **OverwriteConfirm modal**: if the user has unsaved edits in the right column when accepting a propose chip, ask 「上書きしますか？」 first.
- **OnboardingModal** on first visit collects an optional `UserProfile` (level / role / ai_coding_tools / interest_topics). Persisted in `localStorage` key `user_profile_v1`; sent on every `ChatRequest.user_profile`. **Skippable** — defaults to intermediate-level tone. The Navbar settings cog reopens it in edit mode.
- **provider_switch label**: when auto-fallback swaps Gemini → OpenAI mid-turn, render a small 「Gemini 上限により OpenAI に切替」 label under the assistant bubble. (The selector exposes only `GPT` in v1, so this fires only if `auto` is requested directly.)
- **Navbar** is intentionally minimal: logo + 3 nav tabs + settings cog. No export / publish / history buttons until those features exist.
- One theme only (no dark-mode toggle), no mobile layout, no multi-language UI in v1.

## Wire protocol
`frontend/lib/types.ts` mirrors `backend/api/schemas/chat.py`. The SSE envelope is `SseEvent`. Event kinds: session / token / tool_call / source / propose / provider_switch / error / done.
- The frontend always sends `mode="chat"` from a user-typed message; the backend reclassifies to explore/optimize. `mode="draft"` is sent only from the propose-confirm はい flow.
- When `CriticalAgent` lands it adds a **`critique`** event type — additive only. Never reuse the `finding` slot reserved for it.

## User-facing language
All user-facing copy stays in **Japanese**. Code identifiers and comments stay English. No emoji in UI — use lucide-react icons.

## Conventions
camelCase, 2-space indent, no inline comments. Preserve existing component architecture; propose refactors separately. Demo-readiness first: the advisor opens the URL once, first impression decides a lot — onboarding must feel < 1 minute, output must feel concretely better than plain ChatGPT.
