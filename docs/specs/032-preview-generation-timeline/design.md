# Design — preview generation timeline

UI/UX work. User-facing copy stays Japanese (full-width punctuation per L-010); no emoji —
lucide-react only. Locked reference: artifact v3
(`https://claude.ai/code/artifact/4dd4ff0c-9492-4d17-a966-0190cb8e1f94`). Reuses the existing
workspace design tokens in `frontend/app/globals.css` (`--color-accent #4F46E5`, `--color-app-*`,
`app-page-eyebrow`, hairline `--color-app-line`, `--ease-out`); introduces no new palette.

## Flows

**Draft / rewrite generation (the only flow this spec adds UI to):**
1. User accepts a propose card (`confirmPropose`) or clicks 再生成 (`handleRegenerate`). `useChatStream`
   resets `draftOutput = ''`, `phases = []`, sets `isStreaming = true`, `activeMode = 'draft'`.
   `OutputEditor` auto-switches to the プレビュー tab (existing behaviour).
2. Backend `phase` events arrive: `main active` → `main done` → `knowledge active` → (blocking gather)
   → `knowledge done {sources}` → `content active` → (blocking generate) → `content done {chars}`.
   The preview area shows the timeline, advancing per event; the editor is still empty.
3. First `token` arrives → editor becomes non-empty → timeline unmounts → article (ReactMarkdown of
   `value`) renders in the same area and fills as tokens flood in.
4. `done` → queue drains → `isStreaming = false`. Article stays; SourcesList renders under it
   (existing). The left column’s coarse `記事を生成中…` banner flips to done (existing spec-006 UI).

**Non-draft stages (brief_suggest / outline / analyze) and free-chat:** unchanged — no `phase` events,
no timeline; left column keeps its existing progress treatment.

## Layout & states

Rendered inside the existing `.preview` region of `OutputEditor`’s プレビュー tab. Three-way branch:

| Condition | Render |
|---|---|
| `isStreaming && value.trim() === ''` | **GenerationTimeline** (the pipeline) |
| `value.trim() !== ''` | Article (existing `ReactMarkdown` + `SourcesList`) |
| `!isStreaming && value empty` | Existing EDITORIAL CANVAS placeholder |

**GenerationTimeline structure** (from artifact v3):
- Header row: `生成パイプライン` label + step counter `N / 3` (Inter, tabular-nums) + overall elapsed
  `12.4s` (tabular-nums, updates ~10 fps via `requestAnimationFrame`).
- Vertical rail of 3 step rows; each row = state node + body + trailing metric:
  - **Node states:** 待機 = hollow ring (`--color-app-line`); 実行中 = accent-soft fill + rotating
    accent arc + soft pulse halo; 完了 = solid accent + white check (lucide `Check`, size 12).
  - **Rail connector** between nodes: accent for done/active segments, hairline for pending.
  - **Row body:** latin role eyebrow (`MAIN · 進行管理`, with a `決定論` tag on Main), then the JP step
    description. Knowledge row shows a descriptive sub-step checklist while active (see Copy); Content
    row shows input chips + an indeterminate sweep bar while active.
  - **Trailing:** 実行中 (accent) while active; on done a metric (`5 件の出典` / `約 1,850 字`) + elapsed
    (`3.4s`, faint); 待機中 pill while pending.
- Footer hint line (dashed top border, faint): tells the user the timeline will vanish into the body.

**Per-step state source:**
- State (待機 / 実行中 / 完了) is driven purely by received `phase` events, not a timer.
- The overall elapsed and the pulse / spinner / indeterminate motion are cosmetic timers.
- The Knowledge sub-step checklist advances on a local timer *within* the knowledge-active window — it
  is a descriptive affordance (user-approved), carries no numbers, and collapses to all-done when the
  `knowledge done` event arrives.
- Numbers come only from event metas: `sources` = `len(_dedupe_sources(sources))`,
  `chars` = `len(final_text)`. No fabricated / quality numbers (red-line compliant).

**Reduced motion:** under `prefers-reduced-motion: reduce`, disable the spinner arc, pulse halo,
indeterminate sweep, and sub-step blink; keep static state styling. Timeline region is
`role=status aria-live=polite`.

**Backward-compat / empty-phases:** if `isStreaming && value empty && phases.length === 0` (old
backend, or before the first event), render a minimal fallback — the existing pinging pill copy
`生成中` centered — never a blank box.

## Copy (Japanese, full-width punctuation)

- Header: `生成パイプライン` · counter `N / 3` · elapsed `NN.Ns`
- Step roles (latin eyebrow): `MAIN · 進行管理`（tag `決定論`）/ `KNOWLEDGE · 根拠グラウンディング` /
  `CONTENT · 執筆`
- Step descriptions:
  - Main: active `ブリーフと構成を確定…` / done `構成を確定`
  - Knowledge: active `根拠・出典を収集…` / done `出典を収集`
  - Content (draft): active `本文を生成…` / done `記事が完成`
  - Content (rewrite): active `改善版を生成…` / done `改善版が完成`
- Knowledge sub-steps (draft): `コーパスから関連記事を検索` / `Web を検索（web_search 時）` /
  `各出典の公開状況を判定`; (rewrite) first item → `改善向けクエリでコーパスを検索`
- Content input chips (draft): `参照` `Analysis 統計` `Style 文体` `関連記事 3件`;
  (rewrite) prepend `既存本文`
- Metrics: `{n} 件の出典` · `約 {n} 字`（`toLocaleString('ja-JP')`）· per-step `{s}s`
- Trailing states: `実行中` / `待機中`
- Footer hint: active-content → `執筆エージェントが本文を生成中。完了するとこの表示は消え、本文に切り替わります。`;
  otherwise → `根拠を収集中。完了するとこの表示は消え、本文に切り替わります。`

## Decided by user
- Scope limited to draft / rewrite generation (right editor column) — free-chat is future.
- Knowledge sub-steps are a frontend descriptive affordance; backend stays phase-level (gather untouched).
- On completion the timeline fully disappears (no collapsible re-open) and the article takes the space.
- Metrics shown are process metrics from real event data; no quality/critique number is introduced.
