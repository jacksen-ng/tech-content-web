# Requirement — silent internal prompts

- **Status:** implemented
- **Spec:** 005-silent-internal-prompts

## Problem / why now
Guided-writing actions currently send instruction-like `message` strings to `/chat/stream` and the frontend renders those strings as visible user chat messages. During brief suggestion, outline generation, analysis, and regeneration, this exposes internal prompt text such as "ブリーフ候補を作ってください" even though the user clicked a structured UI action. This makes the app feel like a raw chat wrapper instead of a guided content-writing tool.

## In scope
- Hide internal workflow request text from the visible conversation.
- Show a user-facing action loading state while the request is running.
- Keep sending the request payload to the backend exactly as needed for GPT.
- Preserve visible assistant output, proposal cards, brief suggestions, errors, and draft streaming.
- Keep normal user-typed chat messages visible if the generic chat path is used.

## Out of scope
- Changing the backend `/chat/stream` contract.
- Changing prompt wording or article quality rules.
- Adding a new activity log, publishing flow, or conversation history feature.
- Any engagement score, predicted likes, or numeric quality surface.

## Impact map
- **Frontend/UX:** Add a frontend-only silent request option for structured workflow actions. The left conversation should show assistant results/proposals, not internal user prompts. During silent workflow actions, show an action-specific loading row and button label so users know the app is working.
- **Backend/API:** No API contract change. `ChatRequest.message` remains required and is still sent to the backend. The 5-agent loop and provider abstraction are unchanged.
- **Data/DB:** n/a. No persistence, crawler, GCS, or DB changes.
- **Cross-cutting:** No new dependencies. Scope remains AI-coding / vibe-coding content generation. Security improves slightly because internal prompt-like text and pasted source snippets are less likely to be mirrored into the UI. Rollout is a frontend behavior change with narrow blast radius.

## Acceptance criteria
1. Clicking `ブリーフ候補を作る` does not add a visible user message containing the internal prompt.
2. Clicking `構成案を作る` does not add a visible user message containing the internal prompt or raw topic notes.
3. Clicking `分析する` for existing content does not add the internal analysis instruction as a visible user message.
4. Regenerating from the editor still sends feedback to GPT but does not append the internal regenerate instruction to the visible conversation.
5. Assistant messages, `brief_suggestions`, proposal cards, errors, and draft output still render normally.
6. The backend receives a non-empty `message` and existing workflow payloads remain valid.
7. While each structured action is running, users see a Japanese loading label describing the current operation, not implementation wording such as "feed prompt".

## Delegated decisions
- User explicitly chose that prompt text should be fed to GPT silently and not shown in the app UI.
- User explicitly chose to show a lightweight action-specific loading state while GPT work is running.
- Implementation uses a frontend-only silent flag rather than changing the backend API.

## Open questions
None.
