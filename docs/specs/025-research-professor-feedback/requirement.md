# Requirement — Research page: professor feedback round

- **Status:** implemented
- **Spec:** 025-research-professor-feedback

## Problem / why now

Professor feedback: too much undifferentiated text; positioning needs an
existing-vs-this-research comparison table; the design section must state
method / data / results explicitly; title should use 分野 and the
「〇〇を用いた」 pattern.

## In scope (`ResearchPage.tsx` + `globals.css`)

1. Hero h1 → 「AIコーディング分野における階層的重回帰を用いた要因分析と執筆支援システム」(user-chosen).
2. 04 位置付け: replace the three condition cards with a two-column comparison
   table (観点 | 既存研究 | 本研究, 5 dimensions); keep gap note + 意義 cards.
3. 05 研究設計: rewrite rows as explicit データ/方法 items WITH real numbers
   (population 8,242 → n=1,000 fixed-seed random sample; hierarchical regression
   two-block design; robustness checks incl. VIF < 5, top-1% drop).
4. 06 主な結果: add traceable stats — R² 0.207 → 0.278 (ΔR² 0.071), follower
   β=+0.38, code blocks β=−0.21, headings upper-tail 0.11→0.49, external links
   n.s. — ALL traced to `qiita-ai-coding-analysis/reports/results.md` (user
   approved amending the number-free-except-ΔR² presentation rule of spec 021).

## Out of scope

`/slide` (explicitly excluded by user — its stale title flagged in the report);
other pages; any number not present in reports/results.md.

## Acceptance criteria

1. New title renders in hero.
2. 04 shows the 3-column table (dimension | prior work | this study), 5 rows.
3. 05 reads as data/method items with the sampling numbers.
4. 06 carries the R² progression and coefficient signs with values; every number
   matches reports/results.md.
5. Container build passes; visual walk OK.

## Delegated decisions

Table dimensions and Japanese phrasing drafted by Claude from existing page
content + results.md; numbers verbatim from the report.
