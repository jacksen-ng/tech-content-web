# Requirement — Record the settled research-presentation rule

- **Status:** implemented
- **Spec:** 028-research-presentation-rule

## Problem / why now

The public research title and positioning have been finalized, and the graduation presentation has
a strict eight-page limit. Future agents need a small always-on constraint so they do not restore the
old title or expand the deck beyond eight pages. The full Claude PPT-generation prompt is a one-time
deliverable and must not be stored in the repository.

## In scope

- Add one concise settled-decision paragraph to `AGENTS.md`.
- Record the exact title `AIコーディング記事のコミュニティ反応分析と執筆支援`.
- Require presentation/deck deliverables derived from `/research` to use exactly eight pages/slides,
  including the title page, and to compress content instead of appending slides.

## Out of scope

- Saving the Claude PPT prompt in the repository.
- Editing `/research`, `/slide`, presentation assets, research results, backend, data, dependencies,
  deployment configuration, or any other project guidance.

## Impact map

- **Frontend/UX:** n/a; no rendered UI changes.
- **Backend/API:** n/a; no API, agent, provider, or quality-number changes.
- **Data/DB:** n/a; no data, crawler, source, or schema changes.
- **Cross-cutting:** One always-on instruction changes future presentation work only. No dependency,
  security, privacy, observability, or rollout impact. Blast radius is limited to future agent behavior.

## Acceptance criteria

1. `AGENTS.md` contains the exact settled title.
2. `AGENTS.md` states that the presentation is exactly eight pages/slides including the title page.
3. The rule instructs future agents to compress content rather than add slides.
4. No long PPT prompt or additional presentation details are added to `AGENTS.md`.
5. Markdown structure and the existing hard rules remain intact.

## Delegated decisions

- The user selected option C: deliver the prompt in chat only and store only the concise stable rule.

## Open questions

(empty)
