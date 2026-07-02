# Design — workflow progress UI

User-facing copy stays Japanese. No emoji. Icons use existing `lucide-react`.

## Flows

### Generate new / brief suggestions
1. User selects `新しく記事を作る`.
2. User enters an idea or fragments.
3. User clicks `ブリーフ候補を作る`.
4. The left panel shows a compact progress row with `AI がブリーフ候補を作成中…`.
5. When the response completes, brief candidate chips and fields update.
6. No assistant chat bubble is appended for the brief-suggestion turn.

### Generate new / outline proposal
1. User edits or accepts brief fields.
2. User clicks `構成案を作る`.
3. The left panel shows `AI が構成案を作成中…`.
4. When the response completes, the generated proposal appears in a structured result card with the existing accept / decline actions.
5. The result card is associated with the workflow, not displayed as a normal assistant bubble.

### Improve existing / analysis
1. User selects `既存の記事を改善`.
2. User pastes content and clicks `分析する`.
3. The left panel shows `AI が内容を分析中…`.
4. When the response completes, advice and any proposal appear as a structured workflow result.
5. Internal analysis text and assistant content do not appear as a regular chat transcript.

## Layout & states

### Left workflow panel
- Keep the fixed left column and existing workflow selector, form controls, and model selector.
- Add a compact progress/step surface inside the workflow panel:
  - Default: quiet, no extra visual weight when idle.
  - Loading: spinner icon plus action label.
  - Completed with result: structured card below the relevant workflow controls.
  - Error: keep existing app error behavior; do not introduce a second error pattern.
- Do not add a separate chat transcript for workflow actions.
- If a future true chat path is used, normal `ConversationList` can remain available for visible conversational messages only.

### Result card
- Use small, work-focused styling consistent with the existing proposal card.
- Show assistant text only when it is useful for the next decision, such as outline/advice.
- Show `PromptProposalCard` inside the result when a `propose` event exists.
- Show source pills below the result when sources exist.
- Show provider-switch label below the result when present.
- Brief-suggestion-only responses may suppress the result card entirely if all useful information is already represented in fields/chips.

### Loading copy
- Brief suggestion: `AI がブリーフ候補を作成中…`
- Outline proposal: `AI が構成案を作成中…`
- Existing-content analysis: `AI が内容を分析中…`
- Draft generation: `記事を生成中…`
- Regeneration: `指示を反映して再生成中…`

## Copy
- Do not use visible wording such as `prompt`, `feed`, or `GPT に送信`.
- Existing labels remain:
  - `ブリーフ候補を作る`
  - `構成案を作る`
  - `分析する`
  - `完成記事を生成しますか？`
  - `はい`
  - `いいえ`

## Decided by user
- Brief/progress work should not be represented as a chat-like transcript.
- The user should still understand current progress through workflow status.
- The recommended approach is a workflow status/result surface, not a full activity log.
