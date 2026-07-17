# Requirement — Research page restructure (8-page thesis layout)

- **Status:** implemented
- **Spec:** 024-research-page-restructure

## Problem / why now

The `/research` page's section order does not match the thesis-presentation
structure the user wants (背景/目的 → 関連研究 → 位置付け → 自研究 → 予定), the hero
carries caption texts the user wants removed, and the 背景 prose reads too small.

## In scope (all in `frontend/components/research/ResearchPage.tsx` + `globals.css`)

1. Hero: delete the `卒業研究` eyebrow, the `research-lead` paragraph and the
   `research-clarification` paragraph. Keep the h1 unchanged.
2. Section order/numbering becomes: 02 背景・研究目的 (merge current 01+02),
   03 関連研究 (current 09 references + the four research-stream contrasts moved from
   current 03), 04 研究の位置付け (three condition cards + gap note + the three 意義
   cards merged in, per user decision), 05 研究設計, 06 主な結果 (keeps dark tone),
   07 執筆支援システムへの接続, 08 今後の予定 (retitled from 限界と今後の課題,
   items rewritten in plan tone per user decision — same facts, no new claims).
3. 背景 prose: bold + larger (new CSS modifier).

## Out of scope

- `/slide` (explicitly excluded by user), homepage, any data/content beyond the
  listed sections; the ΔR² highlight and all factual statements stay unchanged.

## Impact map

- **Frontend/UX:** one component file + one CSS block; ScrollReveal wrappers and
  ResearchSection shell unchanged. **Backend/API / Data:** n/a.
- **Cross-cutting:** none (no deps, no numbers invented — 予定 rewrite preserves the
  existing five facts in future phrasing).

## Acceptance criteria

1. Hero shows only the h1 (no eyebrow, no captions).
2. Sections render in order 02–08 with the titles above; references appear in 03.
3. 意義 cards render inside 04; standalone 意義 section gone.
4. 08 titled 今後の予定 with plan-tone items; no factual drift.
5. 背景 prose visibly bolder and larger than other section prose.
6. Container build passes; page renders without console errors.

## Delegated decisions

- 意義 merged into 04 位置付け (user-chosen). 予定 rewritten in plan tone (user-chosen).
- Heading rendered as 背景・研究目的 (naka-guro for the user's "背景/研究目的").

## Open questions

(none)
