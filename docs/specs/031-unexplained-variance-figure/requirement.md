# Requirement — Unexplained-variance hypothesis figure + /slide page

- **Status:** implemented <!-- user in-browser view of /slide still pending; all other criteria verified -->
- **Spec:** 031-unexplained-variance-figure

## Problem / why now

The deck now shows what the model explains (20.7% + 7.1%) but has no dedicated visual for
the dominant 72.2% unexplained share — the first thing an advisor will probe. Unexplained
variance cannot be numerically decomposed, so the figure must communicate *candidate*
factors honestly (as hypotheses) without inventing any numbers. The user explicitly scoped
this to the AI-coding study's own data — no professor/python-corpus comparison.

## In scope

- New chart script `scripts/plot_unexplained_map.py` (report + transparent slide variants
  via the shared `chart_style.py`): the familiar three-segment 100% bar on top with the
  72.2% segment visually emphasized, exploded downward into dashed, number-free hypothesis
  boxes labeled as 仮説・未測定.
- Hypothesis categories limited to what `results.md` already supports: unmeasured content
  quality / author-side factors beyond reach (Limitation 8), diffusion dynamics excluded
  by design (Limitation 4), relations outside the linear model, and random variation
  (existing figure-legend wording 未測定の要因・モデル外の関係・ランダムな変動).
- Short parallel EN/JP addition to `results.md` §2b-adjacent text referencing the new
  figure and stating why the unexplained share is not decomposable.
- One new `/slide` page (分析結果③, kind `unexplained`) after the breakdown slide,
  rendered natively in React with the same content; deck grows 11 → 12 pages.

## Out of scope

- Any professor-baseline / python-tag numbers or comparison framing (user-excluded).
- Any numeric split, percentage, or size-implied ranking inside the 72.2% (red line:
  unexplained variance is not decomposable; boxes are equal-weight hypotheses).
- New statistics, model changes, `/research` page changes.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** `frontend/app/slide/page.tsx` only — one new slide entry + one new
  `SlideKind` renderer; no new routes/components/deps.
- **Backend/API:** n/a.
- **Data/DB:** n/a — script reads existing `phase3_results.json` aggregates only.
- **Cross-cutting:** research sub-project stays local-only; no new dependency. The only
  numbers rendered are 20.7 / 7.1 / 72.2 (traced to `phase3_results.json` via the same
  loader pattern); hypothesis boxes carry no numbers. L-005/L-006/L-009/L-010 apply.

## Acceptance criteria

1. Script runs in the project Docker env and writes report + slide PNGs; the top bar's
   rounded values total 100.0 (re-rounded guard per L-009); slide variant is transparent
   with no suptitle.
2. Hypothesis boxes contain no digits or percentages; they render dashed with an explicit
   仮説・未測定 label, and the diffusion box notes the by-design exclusion of early
   diffusion (mediator problem).
3. `results.md` gains matching EN/JP sentences + figure references with full-width JP
   punctuation (normalized per L-010).
4. `/slide` shows the new 分析結果③ page with identical wording; frontend builds in the
   container and renders correctly in the browser; all new files appear in `git status`.

## Delegated decisions

- Exploded-view layout (bar on top, dashed hypothesis boxes below) chosen over a
  standalone gray-block figure — ties into the established figure family (this session).
- AI-coding data only; comparison framing dropped (user decision, this session).

## Open questions

(empty)
