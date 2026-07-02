# Design — silent internal prompts

## Flows
- **Generate new / brief suggestions:** User enters an idea or fragments and clicks `ブリーフ候補を作る`. The app sends the full internal request silently. The visible conversation shows only the assistant result once it streams back.
- **Generate new / outline:** User clicks `構成案を作る`. The app sends topic notes and the structured brief silently. The visible conversation shows the assistant outline/proposal, not the raw internal instruction.
- **Improve existing / analyze:** User pastes content and clicks `分析する`. The app sends the existing content and brief silently. The visible conversation shows analysis/advice, not the internal analysis command.
- **Editor / regenerate:** User enters feedback in the editor regenerate control. The app sends feedback silently to draft mode and streams the regenerated Markdown into the editor.

## Layout & states
- No new screen or workflow step is added.
- Default state is unchanged.
- Loading state adds one lightweight status row near the workflow controls using the existing visual language. It appears only while a workflow action is streaming.
- Buttons remain disabled while streaming and their labels switch to the action-specific loading text where the relevant panel can infer it.
- Empty/error state remains unchanged; errors still show in the existing error toast.

## Copy
- Existing Japanese button labels remain unchanged.
- Brief suggestion loading: `AI がブリーフ候補を作成中…`
- Outline loading: `AI が構成案を作成中…`
- Existing-content analysis loading: `AI が内容を分析中…`
- Draft generation loading: `記事を生成中…`
- Regeneration loading: `指示を反映して再生成中…`
- Do not use implementation wording such as `feed`, `prompt`, or `GPT に送信`.

## Decided by user
- Internal prompt text should not be displayed to the user as a chat message.
- GPT should still receive the needed prompt and structured parameters.
