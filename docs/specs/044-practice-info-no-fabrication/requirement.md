# Requirement — Practice-information elicitation and no-fabrication guard

- **Status:** implemented (2026-10-02; browser checks T8-T9 waived)
- **Spec:** 044-practice-info-no-fabrication

## Problem / why now
Study 2 (the November reader experiment) compares articles written with ordinary chatbot support
(condition 1) against articles written with this system (condition 3). The research plan sent to
the advisor on 2026-09-23 promises that condition 3 organizes prerequisites, environment and
versions, the expected and actual results, how to verify the outcome, and conditions where the
method does not apply; that missing information is gathered through follow-up questions; and that
the AI never writes verification the author did not perform. The live `generate_new` flow does
none of this. Its brief has no fields for these items, its follow-up only asks for the topic,
readers and purpose, and `backend/agents/workflow.py:386` instructs the outline step to add
environment, version, verification date and expected-versus-actual headings when the brief lacks
them, which invites the generator to invent that content. Condition 3 must match the plan before
the advisor reviews the experiment plan at the last seminar in October 2026.

## In scope
- Five new optional brief fields for the `generate_new` flow: prerequisites, environment and
  versions, verification method (how to confirm success and what should be seen), actual result
  (what the author observed), and limitations (where the method does not apply).
- A one-time follow-up before the outline is generated when the environment or verification
  method is empty. The author can fill the fields or continue without them.
- A generation guard. Environment, versions, results, verification and numbers appear only when
  the brief or grounded evidence supplies them. The article always has a verification section;
  when the author gave no verification method, that section states that the author has not
  verified it.
- Removal of the outline instruction that fills missing practice information.

## Out of scope
- The `improve_existing` flow. Its analysis already reviews these dimensions (spec 034).
- AI-generated suggestions for the five new fields. Only the author fills them.
- A switch to hide the verification section. The element comparison in study 2 removes it by
  hand in the editor.
- Making any new field mandatory.
- The experiment protocol itself, the reader tasks and the Google Form.
- Any numeric quality or engagement surface (CLAUDE.md §6 and §8.1 stay untouched).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** a new 実践情報 group inside the existing brief form on `/workspace`
  (`frontend/components/workflow/WorkflowPanel.tsx`, non-compact mode only), five text fields with
  Japanese labels and placeholders, and an inline follow-up block shown when 構成案を作成 is clicked
  with the environment or verification method empty. `ArticleBrief` in `frontend/lib/types.ts`
  gains five optional fields. The follow-up acknowledgment is local component state, reset when the
  workflow is switched or a new article is started. Existing suggestion merge
  (`withSuggestedDefaults`) already preserves author-entered values. See design.md.
- **Backend/API:** `ArticleBrief` in `backend/api/schemas/chat.py` gains five optional, length-capped
  string fields. This is additive; old clients that omit them keep working. `/chat/stream` SSE events
  are unchanged. `backend/agents/workflow.py`: labels and `brief_context` include the new fields;
  `outline_support_prompt` stops instructing the model to fill missing practice information and
  always asks for a verification heading; the static `outline_from_brief` gains a 確認方法 heading.
  `backend/agents/content_agent.py`: `_brief_block` renders the new fields, and a Japanese
  no-fabrication rule block is added to the generation prompt for `generate_new` workflow
  generations only. `BRIEF_SUGGESTION_SCHEMA` and `parse_brief_suggestions` are not extended, so
  the model cannot populate the new fields. The 5-agent loop, tool gating, grounding and provider
  abstraction are untouched. No numeric quality claim is added.
- **Data/DB:** n/a. Briefs are request payloads; no schema, R2 layout or crawler change.
- **Cross-cutting:** no new dependency. Domain scope unchanged (AI-coding articles). No secrets.
  Rollout is a normal Git-integration deploy of both Vercel projects. Blast radius is limited to
  `generate_new` outline and article text; sign-in, chat mode, improve flow and public pages are
  unaffected. Live LLM verification costs a handful of generation calls.

## Acceptance criteria
1. The brief accepts and round-trips the five new fields through `/chat/stream`; requests without
   them behave as before.
2. Brief suggestions never populate the five new fields, even when the model returns values for
   them.
3. The outline prompt no longer asks the model to supply missing environment, version,
   verification-date or result information, and every outline (LLM or static) contains a 確認方法
   heading.
4. With all five fields empty, a generated `generate_new` article contains a verification section
   stating that the author has not verified it, and contains no environment version numbers,
   execution results or success claims that are absent from the brief and the evidence.
5. With the fields filled, the generated article uses the author's environment and verification
   method and does not contradict the stated actual result.
6. Clicking 構成案を作成 with the environment or verification method empty shows the follow-up once;
   入力する returns to the form without sending, 未確認のまま進む sends the request, and no other path
   reaches the outline stage without passing this check.
7. Chat mode, the improve flow and the existing brief fields behave as before.

## Delegated decisions
- Field set: the five fields above (user answer 1a, 2026-10-02).
- Follow-up: ask once when the environment or verification method is empty; the author may
  continue unverified (2a).
- Missing information: never invented; the verification section states 著者は未確認 when no method
  was given (3a).
- Scope: `generate_new` only (4a).
- New fields are author-only and excluded from AI suggestions (recommendation accepted with 1a-4a).
- No toggle for the verification section; the element comparison edits the article by hand
  (recommendation accepted with 1a-4a).

## Open questions
(none)
