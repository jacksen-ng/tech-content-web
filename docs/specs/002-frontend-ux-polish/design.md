# Design — frontend UX polish (workspace)

UI/UX work. User-facing copy stays Japanese; no emoji (lucide-react for icons). Locked architecture
preserved: two columns, single 「送信」, propose → draft, OnboardingModal on first visit.

## Tokens (the foundation — applied via `app/globals.css` `@theme`)
Current theme is a flat monochrome "ink" set (white / #F8F9FA / #E9ECEF / #1A1A1A / #6C757D / black)
with cramped 10–11px labels and mismatched padding (left `p-8` = 32px vs right `px-12` = 48px).

Proposed:
- **Palette** — keep the editorial near-monochrome base, refine it, and add **ONE restrained accent**:
  - base text `#18181B`, muted `#71717A`, border `#E4E4E7`, surface `#FAFAFA`, bg `#FFFFFF`.
  - **accent — proposed `#4F46E5` (indigo-600)**, used *sparingly*: focus rings, active tab/stage
    indicator, links, the streaming pulse. Primary action buttons stay near-black (`#18181B`) so the
    accent reads as an accent, not a theme. **DECIDED (Phase-2 gate): Option A — accent = indigo `#4F46E5`.**
- **Spacing rhythm** — standardize column horizontal padding to a single scale (proposed `px-8` / 32px
  both columns; vertical `py-6`). One radius token (`rounded-lg` for cards/inputs, `rounded-md` for chips).
- **Type scale** — retire `text-[10px]` / `text-[11px]` micro-labels. Section labels → `text-xs`
  (12px) with `font-medium`, normal case (drop the cryptic single-word labels). Body `text-sm`.
- **Depth** — one subtle shadow token for raised cards (propose card, onboarding); 1px borders elsewhere.

## Flows (unchanged — only their presentation changes)
- **First visit:** OnboardingModal opens over the workspace → skip/save → workspace.
- **Compose:** type intent in left textarea → 「送信」 → assistant streams in left column → on
  convergence a propose chip appears → 「はい」 streams the article into the right editor.
- **Quick-start (new affordance, same flow):** empty state shows example-topic chips → click prefills
  the textarea (user still presses 「送信」) — accelerates the 30-second first-value goal.

## Layout & states (per component)

### `app/globals.css`
- Default: new tokens. No new states.

### `shell/Navbar`
- Refine wordmark spacing; active `NavTab` gets the accent underline/indicator; settings cog gets a
  hover surface + tooltip-title 「設定」. States: default / active-tab / hover.

### `intent/IntentColumn`
- **Header:** replace the cryptic "編集者 / 対話しながら下書きを作ります" with a clearer titled header
  + one-line value prop. Keep `StageBreadcrumb`, restyle to use the accent for the current stage.
- **Provider selector:** demote from a full-width labeled section to a small inline control (e.g. a
  compact "GPT" pill or a label-less segmented control) low in the panel — it is a single option.
- **Empty state:** fix copy (see Copy); add ≥ 3 example-topic quick-start chips.
- States: empty (value prop + quick-starts) / has-conversation (list) / streaming (input disabled).

### `intent/ConversationList` + `PromptProposalCard`
- Bubbles: keep user = filled dark, assistant = light surface; add clearer role affordance (small role
  label or tighter alignment), more generous line-height and spacing, refined radius.
- Propose card: raise with the shadow token + accent left-border when `pending`; keep はい/いいえ;
  keep the accepted/declined dimmed states. No copy change to the confirm question.
- `provider_switch` label: keep, restyle to muted caption.

### `intent/IntentTextarea`
- Refined border + accent focus ring; the 「送信」 button gets a clear primary style + disabled state
  while streaming; show a subtle hint (Enter to send / Shift+Enter newline) if already supported.

### `output/OutputEditor` + `OutputColumn`
- Tabs (編集 / プレビュー): refined segmented control, accent active indicator. Align header padding to
  the new rhythm (match left column). "生成中" indicator: keep, restyle to accent pulse.
- Editor textarea + preview: consistent `px-8` padding; preview keeps the prose styling, widen tasteful
  max-width. States: edit / preview / empty (refined guidance copy) / streaming (forced preview, current).

### `onboarding/OnboardingModal`
- Tighten spacing and section labels (normal-case, `text-xs`); group the 4 sections with clearer rhythm;
  primary 「保存する」 + secondary 「スキップ」 restyled to the button system. States: open / closed;
  keeps skippable behavior. Reinforce the < 1-minute feel (concise helper copy).

## Copy (Japanese — exact, user-facing)
- **Fix stale empty-state copy** (`IntentColumn`, currently references the removed 「生成」 button):
  - Old: 「ここに対話が表示されます。通常の相談は「対話」、記事化したい時だけ「生成」を押してください。」
  - New (proposed): 「まず書きたいテーマを話しかけてください。やり取りの中で、記事化できそうになったら生成の提案が出ます。」
- **Left header value prop (proposed):** title 「下書きアシスタント」 / sub 「対話しながら記事の下書きを作ります」.
- **Quick-start chips (proposed, editable):** 「Claude Code の使い方記事」 /「Cursor で爆速開発」 /「AI コーディングの始め方」.
- All other existing Japanese copy retained.

## Decided by user (Tier-1 UI choices — confirmed at the Phase-2 gate)
- Scope = polish within the locked two-column architecture (no structural change).
- Accent = **indigo `#4F46E5`** (Option A), used sparingly over the refined monochrome base — user-confirmed.
- Add empty-state example-topic quick-starts.
- De-emphasize the single-option provider selector.
