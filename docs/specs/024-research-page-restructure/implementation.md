# Implementation — Research page restructure

- **Proposed branch:** work directly on `main` (matches user's current flow; commit/push per-action approved at Phase 8)

## Slices

1. **ResearchPage.tsx + globals.css** (surface: tcw-frontend)
   - Hero: remove eyebrow + two caption paragraphs.
   - Merge Background+Questions into one `ResearchSection number="02" title="背景・研究目的"`.
   - New 03 関連研究 component: reworded lead + POSITIONING_CONTRASTS rows + REFERENCES list;
     delete the standalone references section.
   - 04 位置付け: keep conditions + note, append 意義 cards; delete standalone 意義 section.
   - Renumber 設計/結果/システム to 05/06/07; retitle+rewrite 08 as 今後の予定 (FUTURE_PLANS const).
   - globals.css: add `.research-prose.is-strong p` modifier (18px / 650 / darker ink).

## Authorized Tier-2 actions

Edits above; `docker compose build frontend` + `up -d --build` + browser verification.
No git actions (per-action at Phase 8), no deletes of files.

## Deviation log

(empty)
