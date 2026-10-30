# Requirement — Add study 2 results to the /slide deck

- **Status:** implemented (2026-10-30)
- **Spec:** 050-slide-study2-results

## Problem / why now
The study 2 v2 reader survey (2026-10-23, n=30) has been analyzed
(`output/study2/v2/analysis/report_ja.md`, gitignored), but the public `/slide` deck still ends
at the system description and carries the pre-spec-025 title. The user wants to present the latest
research to other people with the deck, kept simple.

## In scope
- Title slide: replace the title with the settled short title
  `AIコーディング記事のコミュニティ反応分析と執筆支援` and mention the reader evaluation in the
  subtitle/body.
- 研究目的 slide: add one bullet stating that system-written articles are compared with plain
  generative-AI articles through reader evaluation.
- Three new slides inserted after システム概要 and before 研究の意義:
  1. 評価実験 (design): the two conditions, readers, topics, crossover, measures.
  2. 評価実験の結果: the four pooled means per method and the best-article count against chance.
  3. 読者の声と考察: summarized reader comments per method and a short reason why no difference
     appeared.
- Deck goes from 12 to 15 slides.

## Out of scope
- A future-plans / next-steps slide (the user said 「今後の計画不写」).
- Changing the study 1 slides (分析設計 to 未説明部分), 知見の活用, 提案, システム概要, 研究の意義.
- p-values, confidence intervals, sensitivity analyses, subgroup results (kept out for a simple deck).
- The `/research` page, the reader pages `/r/*`, any backend code.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** `frontend/app/slide/page.tsx` only. Three new slide kinds (`experiment`,
  `evaluation`, `voices`) rendered with existing Tailwind tokens and lucide-react icons; navigation,
  keyboard handling and outer chrome unchanged. Copy in Japanese.
- **Backend/API:** n/a. The quality-number red line (CLAUDE.md §6) covers quality/critique UI
  surfaces; this deck shows research results instead, and every number must trace to the study 2
  analysis output `output/study2/v2/analysis/results.json` (`main.*.system`, `main.*.gpt`,
  `best.system`, `best.expected`), checked by a script in testing.md.
- **Data/DB:** n/a. No raw responses, timestamps, grades or verbatim long comments are shipped;
  comments appear only as short paraphrased summaries.
- **Cross-cutting:** no dependency change. `/slide` is public, so the aggregated results and the
  fact that each article was system- or GPT-written become public; the survey is closed, so this
  no longer affects readers. AGENTS.md's settled rule (decks derived from `/research` are exactly
  8 slides) is overridden for this deck by the user's explicit exception; AGENTS.md and CLAUDE.md
  get a one-line note so the exception is not read as drift (L-020). Blast radius: one public page.

## Acceptance criteria
1. `/slide` has exactly 15 slides; slide 1's title is exactly
   `AIコーディング記事のコミュニティ反応分析と執筆支援`.
2. Slides 12-14 are the three new slides in the order design → results → voices; slide 15 is
   研究の意義, unchanged.
3. Every number on slides 12-13 matches `results.json` after rounding to one decimal (ratings) or
   to an integer (counts), and the wording never claims the methods are equivalent or that the
   system is better.
4. No future-plans content, no p-values, no emoji; all copy Japanese.
5. The frontend production build passes in the container, and the deck renders without overflow at
   1280 px width with arrow-key navigation reaching slide 15.

## Delegated decisions
- Three new slides (design, results, voices + short discussion), placed after システム概要.
- Ratings shown to one decimal; statistical detail reduced to 「統計的に意味のある差はない」.
- Reader comments shown as short paraphrased summaries, labelled 「主な感想（要約）」, not as
  verbatim quotes.
- The closing slide 研究の意義 stays unchanged.
- Colors: system in the deck's blue (#2563EB), GPT in the deck's teal (#0F766E), so neither reads as
  the muted/secondary series.

## Decided by user (2026-10-30)
- Audience: presenting to other people; keep it simple.
- Page count: exception to the 8-slide rule for this deck (15 slides).
- Title: `AIコーディング記事のコミュニティ反応分析と執筆支援`.
- No 今後の計画 slide.

## Open questions
(none)
