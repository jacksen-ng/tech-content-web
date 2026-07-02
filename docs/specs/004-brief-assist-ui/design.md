# Design — brief-assist UI

User-facing copy stays Japanese; no emoji. Icons come from existing `lucide-react`.

## Flows

### Generate New Content
```mermaid
flowchart TD
  A["新しく記事を作る"] --> B{"Start type"}
  B --> C["アイデアがある"]
  B --> D["断片メモから作る"]
  C --> E["User writes clear idea / title"]
  D --> F["User writes fragments / tools / errors / notes"]
  E --> G["Suggest brief candidates"]
  F --> G
  G --> H["User applies or ignores suggestions"]
  H --> I["Topic / readers / tools / purpose / problem / solution ready"]
  I --> J["Generate outline"]
  J --> K["Confirm full article"]
  K --> L["Generate Markdown"]
```

### Improve Existing Content
Keep the existing paste → analyze → confirm rewrite path. It may reuse the same audience/tool
selection controls, but this spec focuses on generate-new.

## Layout & states

### Generate panel
- Header row: `新しく記事を作る` with `切替`.
- Start selector: segmented control:
  - `アイデアがある`
  - `断片メモから作る`
- Input textarea:
  - Idea placeholder: `記事にしたいアイデアや仮タイトルを書いてください。`
  - Fragments placeholder: `試したこと、エラー、使ったツール、メモを断片のまま貼ってください。`
- Primary assist button:
  - `ブリーフ候補を作る`
- Outline button:
  - `構成案を作る`
  - disabled until minimum useful brief is present.

### Topic candidate control
- Label: `トピック`
- Show selectable candidate chips generated from the idea/fragments.
- Include custom input label `自分で書く`.
- Applying a candidate sets `ArticleBrief.topic`.
- The first textarea remains source material, not the canonical topic field.

### Audience control
- Label: `想定読者`
- Provide common chips:
  - `AI 開発を始めたエンジニア`
  - `フロントエンド開発者`
  - `学生`
  - `個人開発者`
  - `チームの開発者`
  - `初心者`
- Include custom input.

### Purpose / problem / solution controls
- Each field has:
  - visible label
  - manual textarea or input
  - generated candidate chips when available
  - `候補を使う` / direct chip click behavior
- Copy:
  - `目的`
  - `問題`
  - `解決`
  - Empty helper: `候補を作るか、自分で書いてください。`

### Tools control
- Label: `使ったツール`
- Multiselect chips:
  - `Claude Code`
  - `Cursor`
  - `GitHub Copilot`
  - `Codex`
  - `ChatGPT`
  - `Gemini CLI`
  - `Cline`
  - `Windsurf`
  - `Devin`
- Include custom entry.

### Hidden reader outcome
- `読後にできること` is not rendered in the form.
- If GPT suggestions infer `reader_outcome`, keep it in hidden `ArticleBrief` state and include it in
  proposal / draft requests.
- Proposal cards may show `読後` only after it is inferred.

### Suggestion loading / error states
- While suggesting: disable suggestion/outline buttons and show compact loading text `候補を作成中…`.
- On suggestion failure: keep current input and show existing bottom-right error surface.
- Suggestions never overwrite manual text automatically; applying is explicit.

## Copy
- Start selector:
  - `アイデアがある`
  - `断片メモから作る`
- Assist:
  - `ブリーフ候補を作る`
  - `候補を作成中…`
  - `この候補を使う`
  - `自分で書く`
- Fields:
  - `トピック`
  - `記事タイプ`
  - `想定読者`
  - `目的`
  - `使ったツール`
  - `問題`
  - `解決`
  - `コード方針`
  - `図解方針`

## Decided by user
- Some users have clear ideas; some only have fragments.
- Topic should not duplicate the first theme textarea.
- Topic, audience, and tools should support options plus custom entry.
- Purpose, problem, and solution can be GPT-generated, but user can ignore or replace them.
- `読後にできること` should be hidden for now and inferred by GPT.

