# Design — workflow-guided writing

UI/UX work. User-facing copy stays Japanese; no emoji. Icons, where used, come from `lucide-react`.
The design keeps the product as a working writing surface, not a marketing site.

## Flows

### Entry
```mermaid
flowchart TD
  A["ワークスペースを開く"] --> B["Workflow selector"]
  B --> C["既存の記事を改善"]
  B --> D["新しく記事を作る"]
  C --> E["Improve workflow"]
  D --> F["Generate workflow"]
```

The selector is the first workspace state. It shows only the two workflow actions in the left
workspace panel; the global navbar remains the brand surface. Onboarding may still open first when
no `UserProfile` exists, but it remains optional and is not part of the article brief.

### Improve Existing Content
```mermaid
flowchart TD
  A["Paste existing content"] --> B["Analyze content"]
  B --> C["Extract draft signals and brief"]
  C --> D{"Reader / purpose / outcome missing?"}
  D -->|Yes| E["Ask one missing question"]
  E --> C
  D -->|No| F["Show improvement advice"]
  F --> G{"Rewrite?"}
  G -->|Yes| H["Generate improved Markdown"]
  G -->|No| I["Editor"]
  H --> J["Compare original / improved"]
  J --> K{"Apply?"}
  K -->|Apply| I
  K -->|Regenerate with feedback| H
  K -->|Edit manually| I
```

### Generate New Content
```mermaid
flowchart TD
  A["Input topic / rough notes"] --> B["Extract ArticleBrief"]
  B --> C{"Minimum brief complete?"}
  C -->|No| D["Ask one missing question"]
  D --> B
  C -->|Yes| E["Propose outline"]
  E --> F{"Approve outline?"}
  F -->|Revise| D
  F -->|Approve| G["Support suggestions"]
  G --> H["Ask full article generation"]
  H -->|Confirm| I["Generate Markdown"]
  H -->|Decline| D
  I --> J["Editor"]
```

## Layout & states

### Workspace entry
- **Default:** Workflow selector inside the existing left workspace panel. Keep the navbar and do
  not repeat the product name or product description inside the panel.
- **Loading:** Buttons disabled only while onboarding or profile hydration is in progress.
- **Error:** Reuse the existing bottom-right error surface.
- **Copy:**
  - Primary action: `既存の記事を改善`
  - Secondary action: `新しく記事を作る`

### Improve intake panel
- **Default:** Large paste textarea, `分析する` button, and a compact brief summary area.
- **After analysis:** Show qualitative analysis, missing questions, and `改善案を見る`.
- **Rewrite ready:** Show `改善版を生成`, `手動で編集`, and later `適用`, `再生成`, `編集を続ける`.
- **Empty:** Paste textarea placeholder explains accepted content.
- **Error:** Keep user content in place; show retry action.
- **Copy:**
  - Heading: `既存の記事を改善`
  - No explanatory subtitle under the heading.
  - Paste placeholder: `改善したい Markdown または本文を貼り付けてください。`
  - Analyze button: `分析する`
  - Advice button: `改善案を見る`
  - Rewrite button: `改善版を生成`
  - Apply button: `適用`
  - Regenerate button: `フィードバック付きで再生成`

### Generate intake panel
- **Default:** Topic / rough notes textarea, guided brief chips/selects, and a conversation area for
  one-at-a-time missing questions.
- **Outline ready:** Show outline card with approve / revise actions.
- **Generation ready:** Show proposal card with full brief summary.
- **Empty:** Topic textarea and example AI-coding prompts.
- **Error:** Preserve current brief and notes.
- **Copy:**
  - Heading: `新しく記事を作る`
  - No explanatory subtitle under the heading.
  - Topic placeholder: `書きたいテーマ、メモ、試したことを入力してください。`
  - Outline button: `構成案を作る`
  - Approve outline: `この構成で進める`
  - Revise outline: `構成を調整する`
  - Generate article: `Markdown 記事を生成`

### Brief fields
Display brief fields as editable, compact controls rather than a long mandatory form.

- `記事タイプ`: チュートリアル / 技術ブログ / トラブルシュート / 学習メモ / プロジェクト紹介 /
  比較記事.
- `想定読者`: beginners / engineers / students / AI developers / frontend developers / team members.
- `目的`: explain a concept / solve an error / introduce a tool / summarize learning / document a project.
- `読後にできること`: understand a concept / fix an error / build a feature / use a tool /
  reproduce a workflow.
- `使ったツール`: Claude Code / Cursor / GitHub Copilot / Codex / ChatGPT / Gemini CLI / Cline /
  Devin / Windsurf / other.
- `問題`: what happened or what gap exists.
- `解決`: how it was fixed or how the article resolves the problem.
- `コード方針`: コードなし / 短いコード例 / 実行できるサンプル / Before / After の差分.
- `図解方針`: 図解なし / スクリーンショット / 概念図 / ワークフロー図.
- Field labels use stronger visual weight than helper text, e.g. `トピック` renders bold enough to
  anchor the form section.

### Shared editor
- **Default:** Markdown textarea plus preview tab/area, preserving the existing OutputEditor pattern.
- **Actions:** `コピー`, `下書きを保存`, `再生成`.
- **Save:** local-only save with a small confirmation label.
- **Regenerate:** Opens or focuses a feedback input; cannot blindly regenerate without feedback.
- **Copy:**
  - Copy: `コピー`
  - Save draft: `下書きを保存`
  - Regenerate: `再生成`
  - Regenerate feedback placeholder: `どのように変えたいですか？`
  - Save confirmation: `このブラウザに保存しました`

### Compare view
- Two panes or stacked sections depending on available width; v1 desktop only.
- Original content is read-only; improved content can be applied into the editor.
- Show a qualitative change summary only, no scores.

## Copy
All product copy is Japanese except the product name and proper nouns. The app may accept English
user input, but assistant questions and UI labels remain Japanese.

Core assistant question pattern:
- `想定読者だけ確認させてください。この記事は誰に向けて書きますか？`
- `読者が読み終えたあと、何ができる状態になっているとよいですか？`
- `コード例は必要ですか？必要な場合、短い断片・実行可能な例・before/after のどれが近いですか？`
- `この内容で構成案を作れます。先に進めますか？`

Review wording must stay qualitative:
- `構成が追いやすいように見出しを整理します。`
- `コードは説明と結びつく箇所だけに絞ります。`
- `リンクは必要な参照だけに絞り、数を増やす目的では使いません。`
- `長い段落は、意味のまとまりごとに分けます。`

## Decided by user
- Two workflows: improve existing content and generate new content.
- Both workflows use guided questions and a shared Markdown editor.
- Publishing is not required now, but the structure should not block future publishing.
- Backend workflow must change alongside frontend flow.
- Loop policy: minimum brief, one missing question at a time, confirmation before full generation.
- 2026-07-01 UI cleanup: do not repeat `Tech Content Web` or the workspace description inside the
  left panel; do not show explanatory subtitles below workflow headings; make field labels visually
  stronger.
