# frontend/

The web app: **Next.js 16 + React 19 + TypeScript 5 + Tailwind v4**. Four surfaces — the public **marketing homepage** (`/`) and **research page** (`/research`, thesis positioning, no AppShell chrome), the guided-writing chat **workspace** (`/workspace`, left conversation column + right editable Markdown editor), and the **Library** page (real corpus data from Cloudflare R2 via the backend, rendered as a client component). A presentation deck lives at `/slide`. Deployed as the Vercel project `tech-content-frontend`, built with `NEXT_PUBLIC_API_URL` pointing at the backend.

## Subdirectory map

| Dir | What it is |
|---|---|
| `app/` | Routes — `page.tsx` (homepage), `workspace/`, `research/`, `library/`, `slide/`, `style-guide/`, `layout.tsx`, `globals.css` |
| `components/` | UI — `home/`, `research/`, `workflow/`, `intent/`, `output/`, `onboarding/`, `shell/`, `ui/`, `critique/`, `library/`, `style-guide/` |
| `hooks/` | `useChatStream`, `useStickyAutoscroll`, `useStageMachine`, `useUserProfile` |
| `lib/` | `api.ts` (fetch), `sse.ts` (stream parsing), `types.ts` (mirrors backend `api/schemas/chat.py`) |
| `public/` | Static assets (`images/workspace-preview.png` for the homepage product shot) |

`AppShell` bypasses the navbar chrome for `/` and `/research` (they carry their own `MarketingNavigation`); all other routes render inside the shell.

## Conventions
camelCase, 2-space indent, **no inline comments**. All user-facing copy stays **Japanese**. **No emoji anywhere — use lucide-react** for icons. Keep `lib/types.ts` in sync with the backend SSE envelope; event types are additive only.

## Full picture (skill)
`tcw-frontend` — stack details, two-column layout, locked v1 UX decisions, ground-truth anchors.
