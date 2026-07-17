# Requirement — Positioning: why Qiita + concrete gap examples

- **Status:** implemented
- **Spec:** 026-positioning-why-qiita

## Problem / why now

Professor-driven iteration: 04 位置付け shows the existing-vs-this-research table
but does not answer "why Qiita as the target" and lacks concrete examples of the
form "X was studied on Stack Overflow; no equivalent exists for Japanese
article platforms".

## In scope (`ResearchPage.tsx` only; reuse existing CSS)

1. 04 gains a "なぜ Qiita を対象とするのか" 3-card block: article-type experience
   sharing / largest Japanese engineer community (会員数 150 万人 — Qiita corp
   release, already reference #1) / officially reported AI-coding article trend
   (reference #2).
2. 04 gains a concrete-examples table (reusing `research-compare-table`):
   3 rows — author reputation (Merchant et al.) / post content features
   (Figl, Mondal, Galappaththi et al.) / writing support (de Souza, Sarker & Ifty)
   — each contrasted with the Japanese-platform gap. Existing search-scope
   disclaimer note covers the "no equivalent found" claims.

## Out of scope

Other sections; `/slide`; new references; any number not already cited.

## Acceptance criteria

1. 04 renders: lead → compare table → gap-examples table → why-Qiita cards →
   note → 意義 cards, all in the bold/enlarged type.
2. Every named study matches an entry in the references list; 150 万人 traces to
   reference #1.
3. Container build passes; visual walk OK.
