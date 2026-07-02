# Requirement — workflow progress UI

- **Status:** implemented
- **Spec:** 006-workflow-progress-ui

## Problem / why now
The guided-writing UI already hides internal workflow prompts, but chat-mode assistant output for brief suggestion, outline, and analysis still appears as ordinary chat bubbles below the left workflow form. During brief generation this makes the product feel like a generic chatbot with form controls attached, rather than a guided article-writing workspace. Users need to understand what the AI is doing without seeing every workflow action as a conversation turn.

## In scope
- Replace ordinary chat-bubble presentation for structured workflow progress with a compact workflow status surface.
- Keep brief suggestions rendered through existing brief fields and chips.
- Keep outline / proposal confirmation visible as a structured card that supports accept / decline.
- Preserve source pills and provider-switch labels when they are attached to a visible assistant result.
- Preserve normal chat-message rendering only for true conversational turns if that path is used later.
- Keep all user-facing copy Japanese and avoid implementation wording such as "prompt", "feed", or "GPT に送信".

## Out of scope
- Backend `/chat/stream` contract changes.
- Prompt wording, agent behavior, article-quality semantics, or data-source changes.
- New dependencies.
- A full activity-log/history feature.
- Any engagement score, predicted likes, or numeric quality surface.
- Mobile layout work.

## Impact map
- **Frontend/UX:** Left workflow panel changes from "form plus chat transcript" to "form plus progress/status plus structured result card". Brief suggestion completion updates fields/chips and should not leave a chat bubble. Outline/analyze completion may show a compact result/proposal card because the user must confirm the next action. Loading states remain action-specific and visible near the workflow controls.
- **Backend/API:** No API contract change. The existing SSE events remain the source of truth. `brief_suggestions`, `propose`, `source`, `provider_switch`, `error`, and `done` handling must keep working. The quality-number red line is unaffected because this UI does not introduce numerical critique or scoring.
- **Data/DB:** n/a. No crawler, source, GCS, or persistence change.
- **Cross-cutting:** No new package. The scope remains AI-coding / vibe-coding / harness-engineering article support. Blast radius is limited to the frontend workspace left column.

## Acceptance criteria
1. Clicking `ブリーフ候補を作る` shows workflow progress while running, fills or offers brief candidates when done, and does not render a normal assistant chat bubble under the form.
2. Clicking `構成案を作る` shows workflow progress while running and renders the generated outline/proposal as a structured confirmation surface, not as a regular chat bubble.
3. Clicking `分析する` shows workflow progress while running and renders advice/proposal as a structured workflow result, not as a regular chat bubble.
4. Visible workflow results still expose necessary actions, especially accepting or declining generated article proposals.
5. Source pills and provider-switch labels still render when attached to a visible workflow result.
6. Error behavior remains unchanged and still exposes the existing Japanese error surface.
7. No backend contract, dependency manifest, or quality-number UI surface is added.

## Delegated decisions
- User accepted the recommended direction: replace brief/progress chat bubbles with a workflow-oriented status and structured result UI.
- Use a lightweight stage/progress treatment rather than a full activity log.
- Preserve the current two-column workspace and existing form controls.

## Open questions
None.
