# Frontend Structure (tech-content-web)

> Internal dev doc. For future-me: open this file and you should be able to recall, within 5 minutes, what stack the frontend runs on, how files are organized, how it talks to the backend, and where every module boundary lives.
> Visual design lives in `frontend-design.md`. Backend (FastAPI) lives in `backend-structure.md`. This file only answers "where does frontend code go, how does it ship, what depends on what."

---

## 0. One-paragraph summary

A **Next.js 16 (App Router) + React 19 + TypeScript 5 + Tailwind v4** SPA-style app. Product name **Tech Content**. UI is **Japanese-only** in v1 (single locale, no i18n framework). Single page: the workspace. It calls **FastAPI directly over SSE** for chat token streaming — no Next.js API routes, no BFF. Deployed to **Cloud Run** as a containerized Node server, co-located with the FastAPI backend in `asia-northeast1`. The `design_code/editorial-ink/` prototype (Vite + Express + Gemini, English UI) is a visual reference only; its server-side wiring and English copy are **not** carried over.

---

## 1. Stack decisions

| Layer | Choice | Why not the alternative |
|---|---|---|
| Framework | Next.js 16 App Router | Vite was the prototype; dropped because Next.js gives routing, server components, fonts, and Cloud Run-friendly Node runtime in one package — fewer moving parts than Vite + custom Express |
| UI runtime | React 19 | Locked by Next.js 16 |
| Language | TypeScript 5 | Required by `CLAUDE.md` §8 + §10 conventions |
| Styling | Tailwind v4 (CSS-first `@theme`) | v4's CSS-native `@theme` block matches the prototype and removes the `tailwind.config.ts` JS layer |
| Markdown rendering | `@tailwindcss/typography` | Matches prototype `.markdown-body` pattern |
| Icons | `lucide-react` | Matches prototype; tree-shakable |
| Motion | `motion` (`motion/react`) | Matches prototype; required for `layoutId` underline + `AnimatePresence` swaps in `frontend-design.md` §5 |
| Backend transport | `fetch` + `ReadableStream` (manual SSE parse) | `EventSource` is GET-only; chat requests are POST with a body. Manual parsing is ~30 lines and avoids a dep |
| State | React `useState` / `useReducer` only in v1 | No Zustand/Redux/Jotai. Single page, single conversation, no cross-route state — anything heavier is premature |
| Deployment | Cloud Run (Node runtime, Next.js standalone output) | `CLAUDE.md` §9 locks this. Static export was considered but the App Router's server components want a Node runtime |

Hard avoid for v1 (mirrors backend doc §8 stance):
- Component libraries (Radix, shadcn, MUI) — the design is small, custom, and monochrome; an off-the-shelf system adds CSS surface area for no payoff
- CSS-in-JS (styled-components, emotion) — Tailwind v4 is the only styling layer
- State libraries — see above
- API client generators (openapi-typescript-codegen, orval) — the contract surface is two endpoints; hand-typed in `lib/types.ts` is faster than wiring a generator

---

## 2. Top-level tree

Root layout: a sibling `frontend/` directory next to `backend/`, so the two repos-in-one-repo stay clearly partitioned.

```
frontend/
├── app/
│   ├── layout.tsx               # Root layout: fonts + shell (Navbar + content container)
│   ├── page.tsx                 # /  — the workspace (Intent + Output columns)
│   ├── library/
│   │   └── page.tsx             # /library  — three-column source grid (placeholder)
│   ├── style-guide/
│   │   └── page.tsx             # /style-guide  — six-card prompt grid (placeholder)
│   ├── globals.css              # Tailwind import + @theme tokens + .markdown-body
│   └── favicon.ico
├── components/
│   ├── shell/
│   │   ├── Navbar.tsx           # Wordmark + route-aware nav tabs + action cluster
│   │   └── NavTab.tsx           # Single tab; renders next/link, motion underline
│   ├── intent/
│   │   ├── StageBreadcrumb.tsx  # Gather → Intent → Draft indicator
│   │   ├── IntentColumn.tsx     # The 400px left column
│   │   └── IntentTextarea.tsx   # Textarea + circular Send button
│   ├── output/
│   │   ├── OutputColumn.tsx     # The right column shell
│   │   ├── DraftPreview.tsx     # Renders streamed markdown via .markdown-body
│   │   └── PlaceholderSkeleton.tsx
│   ├── library/
│   │   ├── SourceColumn.tsx     # Source header + caption + stacked empty cards
│   │   └── EmptySourceCard.tsx  # Low-opacity skeleton + コンテンツは準備中です。
│   ├── style-guide/
│   │   └── PromptCard.tsx       # Title + description + prompt block + コピー button
│   ├── critique/                # v1 §7 surface — undesigned, see frontend-design.md §8
│   │   ├── CritiquePanel.tsx
│   │   └── InlineAnnotation.tsx
│   └── ui/
│       └── Button.tsx           # Ghost / Outline / Solid variants
├── lib/
│   ├── api.ts                   # API base URL + chat() entrypoint
│   ├── sse.ts                   # ReadableStream → token iterator
│   └── types.ts                 # Shared types (Stage, ChatMessage, Finding, ...)
├── hooks/
│   ├── useChatStream.ts         # SSE streaming hook (calls lib/api + lib/sse)
│   └── useStageMachine.ts       # Gather → Intent → Draft reducer
├── public/
├── next.config.ts               # output: 'standalone' for Cloud Run
├── postcss.config.mjs           # Tailwind v4 plugin
├── tsconfig.json
├── package.json
├── Dockerfile                   # Multi-stage build for Cloud Run
└── .env.example                 # NEXT_PUBLIC_API_URL
```

Note: the `critique/` folder is listed because v1 needs it (`CLAUDE.md` §7), but its file contents are blocked on the design questions in `frontend-design.md` §8.

---

## 3. Module boundaries (responsibility + explicit "does not")

| Module | Responsible for | Does NOT do |
|---|---|---|
| `app/` | Next.js routing, root layout, font loading, global CSS | Business logic, fetch calls |
| `components/shell/` | Persistent chrome (Navbar + NavTab); mounted in root layout so it persists across routes | Holding application state |
| `components/library/` | Library page subcomponents (source column, empty card) | Fetching data — that lands when backend `/library` endpoint exists |
| `components/style-guide/` | Style Guide page subcomponents (prompt card) | Owning prompt content — copy lives inline in `app/style-guide/page.tsx` |
| `components/intent/` | Capturing user prompts, rendering the stage breadcrumb | Calling the backend; that's a hook's job |
| `components/output/` | Rendering streamed tokens as markdown | Parsing SSE; receiving raw bytes |
| `components/critique/` | Rendering Findings as inline annotations | Computing Findings — that comes from the backend |
| `components/ui/` | Generic primitives (Button variants) | Anything bound to domain concepts |
| `lib/api.ts` | Constructing requests, holding the API base URL | Parsing streams |
| `lib/sse.ts` | Turning a `ReadableStream` of bytes into typed events | Knowing about endpoints or message shapes |
| `lib/types.ts` | TypeScript types mirroring backend contracts | Runtime validation (out of scope v1) |
| `hooks/useChatStream.ts` | Wiring API call + SSE parser + React state | Rendering |
| `hooks/useStageMachine.ts` | Stage transitions (`Gather → Intent → Draft`) | Holding the conversation itself |

Hard rule: **components never `fetch` directly**. All network goes through `hooks/` (which delegate to `lib/api.ts`). This keeps components purely declarative and makes the SSE flow swappable when streaming details change.

---

## 4. Data flow (frontend → FastAPI)

```mermaid
sequenceDiagram
    participant U as User
    participant C as Component (IntentTextarea)
    participant H as hooks/useChatStream
    participant A as lib/api.ts
    participant S as lib/sse.ts
    participant F as FastAPI /chat (Cloud Run)

    U->>C: submit prompt
    C->>H: chat({prompt, stage, context})
    H->>A: POST {API_BASE}/chat
    A->>F: fetch (SSE, Accept: text/event-stream)
    F-->>A: ReadableStream<Uint8Array>
    A->>S: parseSSE(stream)
    loop streaming
        S-->>H: token | tool_call | finding | done
        H-->>C: appendToken / replaceFindings
        C-->>U: re-render output incrementally
    end
```

**Why direct-to-FastAPI (option B in our pre-write Q3):**
- One fewer hop → cleaner SSE latency
- No Next.js API route to maintain → smaller server runtime in the Next.js container
- CORS is the only cost — handled once in FastAPI middleware, then forgotten

**Implication for the Next.js container**: it serves only static-ish assets and the App Router shell. Its Node runtime barely does any work — keep the container small and the cold start cheap.

---

## 5. SSE wire format (contract with backend)

The backend streams `text/event-stream`. Each event is one of:

| Event | Payload | Frontend handler |
|---|---|---|
| `token` | `{ "text": "..." }` | Append to current draft |
| `tool_call` | `{ "name": "load_skill", "args": {...} }` | Display "loading skill X…" inline; optional in v1 |
| `finding` | `{ "axis": "structural", "value": ..., "explanation": "..." }` | Push into critique state (rendered once §8 design lands) |
| `error` | `{ "message": "..." }` | Show error toast; abort stream |
| `done` | `{}` | Mark stream complete, re-enable Send |

`lib/sse.ts` is the single place that parses this. If the format changes, exactly one file changes.

Hard rule: **never invent a numerical Finding on the frontend** (`CLAUDE.md` §12.4). The frontend only renders what arrives in `finding` events. No fallback "estimated" values, no client-side scoring.

---

## 6. Environment & secrets

| Var | Where | Value | Notes |
|---|---|---|---|
| `NEXT_PUBLIC_API_URL` | Build-time | e.g. `https://api-tech-content-web-xxx.a.run.app` | Embedded into the bundle. Public by definition — never put a secret here |

That is the entire env surface in v1. The Gemini key lives only on the FastAPI side (`CLAUDE.md` §9, backend doc §9). The frontend container **must never** see it.

Local dev: `.env.local` overrides to `http://localhost:8000` (or wherever FastAPI runs). `.env.local` is gitignored.

---

## 7. Dev / Build / Deploy

### 7.1 Dev

```
cd frontend
npm install
npm run dev          # next dev, port 3000
```

FastAPI is expected to be running separately on `:8000`. Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `.env.local`.

### 7.2 Build

```
npm run build        # next build with output: 'standalone'
npm run start        # node .next/standalone/server.js
```

`output: 'standalone'` in `next.config.ts` makes Next.js emit a self-contained server in `.next/standalone/`. This is the artifact the Docker image copies. No need to ship `node_modules` into the container.

### 7.3 Deploy (Cloud Run)

- Multi-stage Dockerfile: builder stage runs `npm ci && npm run build`; runtime stage copies `.next/standalone/`, `.next/static/`, and `public/`
- Listen on `process.env.PORT` (Next.js standalone honors this automatically)
- `min_instances=1` during demo windows with the advisor (cold start of Next.js + React 19 is non-trivial)
- Region `asia-northeast1` (Tokyo), matching the backend
- CI/CD: Cloud Build is the current default (`CLAUDE.md` §11.4 — undecided, but defaulted there)

Cloud Run constraints mirror the backend doc:
- Stateless container — no writes to disk that need to survive a restart
- `$PORT` is injected — never hardcode
- Cold-start sensitivity is bigger for the Node runtime than for FastAPI; lean toward smaller deps

---

## 8. Dependencies and intent

| Package | Used by | Notes |
|---|---|---|
| `next` | All app routing | App Router only; no Pages Router code |
| `react`, `react-dom` | Everything | Pinned by Next.js 16 |
| `typescript` | Build | `strict: true` |
| `tailwindcss` | All styling | v4; CSS-first `@theme` |
| `@tailwindcss/postcss` | Build | Replaces v3's `tailwind.config.ts` for most cases |
| `@tailwindcss/typography` | `.markdown-body` | Required by output prose styling |
| `motion` | `NavTab`, output panel | `motion/react` import path |
| `lucide-react` | All icons | Tree-shakable per-icon imports |
| `next/font/google` | `app/layout.tsx` | Loads **Noto Sans JP** (`--font-sans-jp`, primary), **Inter** (`--font-sans-latin`), **Space Grotesk** (`--font-display`, wordmark only). See `frontend-design.md` §2.2 |
| `@google/genai` | **Not used** | Stays out of the frontend. All Gemini calls happen on the FastAPI side |
| `axios` / `swr` / `react-query` | **Not used in v1** | Plain `fetch` is sufficient for one streaming endpoint |
| `zod` | **Not used in v1** | Backend is the boundary; frontend trusts types |
| `next-intl` / `react-i18next` | **Not used in v1** | Single-locale Japanese; an i18n framework is an unjustified abstraction tax |

**Stance on adding a data-fetching library**: skip until there is a real cache or revalidation problem. A single SSE-streamed conversation does not benefit from SWR or React Query.

---

## 9. Deployment mapping

Cross-reference to `CLAUDE.md` §9 and `backend-structure.md` §9:

| Concern | Frontend | Backend |
|---|---|---|
| Runtime | Cloud Run (Node, Next.js standalone) | Cloud Run (Python, FastAPI) |
| Region | `asia-northeast1` | `asia-northeast1` |
| Secrets | None (only `NEXT_PUBLIC_*`) | Secret Manager (Gemini, Serper) |
| Persistence | None | GCS bucket |
| Cold-start mitigation | `min_instances=1` during demos | Lazy init + same `min_instances=1` |
| CI/CD | Cloud Build (default, see `CLAUDE.md` §11.4) | Same |

---

## 10. Open questions and known risks

| # | Topic | Current stance | Signal that forces a re-decision |
|---|---|---|---|
| 1 | Critique panel module layout | `components/critique/` placeholder folder | Design questions in `frontend-design.md` §8 resolve |
| 2 | Static export vs SSR | SSR (Node runtime) | If we never use server components for anything load-bearing, revisit static export — cold start is meaningfully cheaper |
| 3 | API client codegen | Hand-typed in `lib/types.ts` | Endpoint count > 5 or types drift between FE and BE in PR review |
| 4 | State library | None — local `useState` / `useReducer` only, even with `/library` and `/style-guide` added (those pages hold no shared state) | Needing cross-route or cross-component state that survives navigation |
| 5 | Auth in front of the demo | None | Advisor asks for it, or accidentally-public URL becomes a cost concern |
| 6 | Session persistence | In-memory only | Users complain about losing drafts on refresh |
| 7 | CI/CD pipeline | Cloud Build default | `CLAUDE.md` §11.4 is unresolved — same open question as backend |

---

## 11. Out of scope (anti-scope-creep list)

- **User accounts / auth UI** — `CLAUDE.md` §7
- **Mobile-responsive breakpoints** — `CLAUDE.md` §7, `frontend-design.md` §9
- **Dark mode toggle** — `CLAUDE.md` §7 says pick one and ship; defaulting to light
- **i18n framework / multi-locale UI** — v1 ships Japanese only. Strings live inline in components. If a second locale is ever required, that is the trigger to introduce `next-intl`, not before
- **Service workers / PWA / offline** — demo is online-only
- **A11y audit beyond default semantic HTML** — not a research blocker for v1; revisit before any external publication
- **Direct calls to Gemini from the browser** — Gemini key never leaves the FastAPI side
