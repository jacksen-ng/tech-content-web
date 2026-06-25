# Test results — frontend UX polish (Phase 6)

Run date: 2026-06-22. Verification re-run **inside containers** after an initial (non-compliant)
host run — see Notes.

## Static checks (host grep — read-only, no tooling executed)
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| No stale 「生成」 button copy | `grep -rn "「生成」" components app` | **PASS** | no matches |
| No `text-[10px]/[11px]` micro-labels | `grep -rn "text-\[1[01]px\]"` | **PASS** | none (incl. `PostCard.tsx` fixed — see deviation log) |
| No emoji (lucide icons only) | `grep -rnP` emoji ranges | **PASS** | none; new icon = lucide `Sparkles` |

## Build (authoritative — in container)
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| `next build` passes in the deploy environment | `docker compose build frontend` (node:22-alpine, `npm ci` + `npm run build`) | **PASS** | compiled, 4 routes generated, image `tech-content-web-frontend` exported |

## Lint (in container — builder stage)
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| `npm run lint` clean | `docker build --target builder` + `docker run … npm run lint` | **PARTIAL — pre-existing only** | 7 problems (5 errors, 2 warnings), **all pre-existing**: `page.tsx:40/57`, `OnboardingModal:28`, `OutputEditor:22`, `useUserProfile:16` (`react-hooks/set-state-in-effect`), `critique/*` (`_props` unused). **0 introduced by this change** — the one I added (`IntentTextarea`) was refactored to key-remount prefill and is gone (count 8 → 7). |

## Per-slice behavioral checks (/run) — DEFERRED (pending)
Not yet executed. Require the running app + browser:
- [ ] empty-state quick-start chips prefill the textarea
- [ ] provider selector demoted; 送信 sends; textarea disables while streaming
- [ ] propose chip → はい streams into the right editor; accepted/declined/pending states
- [ ] 編集/プレビュー tabs; padding alignment; streaming pulse
- [ ] active nav tab accent indicator; settings reopens onboarding; onboarding skip/save

## Follow-up fix — 送信 button overlap (2026-06-25)
Regression surfaced from the DEFERRED `/run` pass: the floating 送信 button overlapped the
`Cmd / Ctrl + Enter で送信` hint line. Root cause — the `absolute bottom-3` button was anchored to
the outer `.relative` container, whose height included the hint `<p>`, so the button was pushed onto
the hint instead of the textarea's bottom edge. Fix (`IntentTextarea.tsx`): scope `.relative` to
the textarea + button only; move the hint `<p>` outside that wrapper. Verified in container
(`docker compose up -d --build frontend`) + browser screenshot — button now sits cleanly inside the
textarea bottom-right, hint flows below, no overlap. `next build` passed (no new TS/lint errors).
- Closes the `送信 sends` branch of the deferred check below for layout; behavioral send still pending.

## Follow-up tweak — declutter left-column header (2026-06-25)
User feedback: the small grey texts in the IntentColumn header add no value. Removed the
`StageBreadcrumb` (ギャザー / インテント / ドラフト) and the subtitle `<p>` (対話しながら記事の下書きを作ります);
header now shows only the `下書きアシスタント` title. Minimal change — `stage` prop kept in
`IntentColumnProps` (still passed from `page.tsx`, now dormant) to avoid touching the state-machine
wiring; `StageBreadcrumb.tsx` is now unused (orphaned, not deleted). Verified in container + browser
screenshot; `next build` passed.

## Notes
- **Process correction:** the first build/lint run was on the HOST (`npm run build`/`lint` against
  local `node_modules`), which violates the "run tooling in containers" rule and does not match the
  linux deploy arch. Re-run inside the container per docker-compose. Phase-9 lesson queued:
  *frontend build/lint go through the container, not the host.*
- **Pre-existing lint debt** (`react-hooks/set-state-in-effect`, 5 errors) predates this spec and is
  **out of scope** here. Flag to user: any future CI lint gate would fail on it independent of this change.
