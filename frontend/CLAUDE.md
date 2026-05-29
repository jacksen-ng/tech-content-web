# frontend/

The web app: **Next.js 16 + React 19 + TypeScript 5 + Tailwind v4**. Two surfaces — the single-page chat **workspace** (left conversation column + right editable Markdown editor) and the **Library** page (real GCS data, rendered as a client component). Deployed as Cloud Run Service `tech-content-frontend`, built with `NEXT_PUBLIC_API_URL` pointing at the backend.

## Subdirectory map

| Dir | What it is |
|---|---|
| `app/` | Routes — `page.tsx` (workspace), `library/`, `style-guide/`, `layout.tsx`, `globals.css` |
| `components/` | UI — `intent/`, `output/`, `onboarding/`, `shell/`, `ui/`, `critique/`, `library/`, `style-guide/` |
| `hooks/` | `useChatStream`, `useStickyAutoscroll`, `useStageMachine` |
| `lib/` | `api.ts` (fetch), `sse.ts` (stream parsing), `types.ts` (mirrors backend `api/schemas/chat.py`) |
| `public/` | Static assets |

## Conventions
camelCase, 2-space indent, **no inline comments**. All user-facing copy stays **Japanese**. **No emoji anywhere — use lucide-react** for icons. Keep `lib/types.ts` in sync with the backend SSE envelope; event types are additive only.

## Full picture (skill)
`tcw-frontend` — stack details, two-column layout, locked v1 UX decisions, ground-truth anchors.
