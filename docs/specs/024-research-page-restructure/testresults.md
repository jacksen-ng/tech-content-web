# Test Results — 024 Research page restructure

Run: 2026-07-17, local Docker + browser automation.

| Criterion | Method | Result |
|---|---|---|
| Container build | `docker compose build frontend` | PASS |
| Hero shows only h1 | fresh load screenshot | PASS — no 卒業研究, no caption lines |
| Section order 02–08 | scroll-through screenshots | PASS — 02 背景・研究目的 / 03 関連研究 / 04 研究の位置付け / 05 研究設計 / 06 主な結果 (dark) / 07 執筆支援システムへの接続 / 08 今後の予定 |
| References inside 03; 意義 cards inside 04 | screenshots | PASS — 12 reference links under 03; condition cards + note + 意義 grid under 04; no orphan sections |
| 背景 prose bold + larger | screenshot vs sibling sections | PASS — 18px/650 vs 15px body elsewhere |
| 08 plan tone, no factual drift | screenshot + design.md copy | PASS — five plan items; ΔR² = 0.071 highlight unchanged in 06 |
| git status lists modified files | `git status` | PASS — ResearchPage.tsx, globals.css, spec 024 dir |

## Amendment — page-wide bold typography (2026-07-17)

| Criterion | Method | Result |
|---|---|---|
| Container rebuild | `docker compose up -d --build frontend` | PASS |
| All body text from 03 onward bold + enlarged | browser screenshots (03 references, 04 cards, 08 plans) | PASS — references 14px/650, leads 17px/650, rows 16px/650, cards 15px/650, plans 16px/650 |
| Dark section legible at heavier weight | screenshot | PASS — text brightened to 0.72–0.75 alpha |
