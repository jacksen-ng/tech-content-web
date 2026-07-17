# Design — Homepage research navigation

All user-facing copy stays Japanese. No emoji are used. Existing `lucide-react` icons may be used where
an icon conveys an action rather than decoration.

## Flows

### Homepage orientation

1. The user opens `/` and sees the fixed brand navigation plus one centered title in the first content
   viewport.
2. The user scrolls normally into the product chapter; its short product introduction, workspace action,
   and real workspace screenshot reveal together.
3. Further scrolling reveals specialization, the two writing workflows, the research bridge, and the
   final workspace action as distinct chapters.
4. `記事を書き始める` or `ワークスペースを開く` opens `/workspace`.

### Research entry

1. The user selects `研究について` from the homepage or research-page navigation.
2. `/research` opens at a concise research title and summary.
3. The user reads background, research purpose, method, completed findings, system connection,
   contribution, limitations/future work, and references in one long-form page.
4. The user can return home through the brand or open the workspace from the research-page closing action.

## Layout & states

### Shared marketing navigation

- Fixed full-width transparent bar with the existing bottom hairline and restrained backdrop blur.
- Brand stays left aligned.
- One compact right-aligned action: `研究について` → `/research`.
- On `/research`, the action remains visible but uses a quiet current-page state rather than a second tab.
- Keyboard focus remains visible; the navigation never becomes a detached container.

### Homepage title viewport

- Height: one small viewport minus the fixed navigation height.
- Content: only the exact `h1` title; no eyebrow, supporting sentence, CTA, scroll label, or product image.
- The title remains centered and keeps the existing charcoal-to-indigo treatment on the second line.
- Existing ambient background light may remain subordinate to the title.

### Homepage product chapter

- Begins fully below the first viewport.
- Contains one concise heading, the primary workspace action, and a large screenshot of the real workspace.
- The screenshot sits inside one quiet outer stage, with no duplicated fake browser toolbar or hand-built
  form/editor controls.
- The image uses an informative Japanese alt description and preserves its native aspect ratio.

### Remaining homepage chapters

- Specialization: existing heading plus the three principle descriptions.
- Workflow: existing heading plus the two workflow cards.
- Research bridge: one dark controlled-contrast section with a concise explanation and a link to
  `/research`; it does not duplicate the long-form page.
- Final action: existing final heading and workspace action.
- Each major chapter uses generous separation and an enter-viewport opacity/vertical reveal. Reveal runs
  once; `prefers-reduced-motion` shows content immediately without transform animation.
- Normal scrolling is preserved. No scroll snap, sticky storytelling, or hidden overflow is introduced.

### Research page

- Public editorial page on the same warm-white visual system as the homepage.
- Opening: research title, one-sentence scope, and a clear note that likes represent community response,
  not article quality.
- Body sections:
  1. `研究の背景`
  2. `研究目的と問い`
  3. `研究設計`
  4. `主な結果`
  5. `執筆支援システムへの接続`
  6. `研究の意義`
  7. `限界と今後の課題`
  8. `関連研究・参考文献`
- Use full-width editorial sections and restrained data rows only when a verified completed result needs
  exact values. Never present a dashboard, score card, rank, prediction, or conversion promise.
- Every exact numerical research statement must be traceable to the curated repository research sources.
- Reference links show descriptive titles and open as ordinary accessible links.
- Closing action: `ワークスペースを見る` → `/workspace`.

### Responsive minimum

- Desktop remains the v1 target.
- Below 960px, the single research action remains visible, the title scales down, screenshot width becomes
  fluid, and research sections collapse to one column without adding a mobile-specific workflow.

## Copy

- Homepage title: `AI コーディングの経験を、読まれる技術記事へ。`
- Navigation action: `研究について`
- Product action: `記事を書き始める`
- Research bridge action: `研究内容を見る`
- Research opening clarification: `「いいね」は記事品質そのものではなく、Qiita コミュニティにおける反応の一指標として扱います。`
- Research closing action: `ワークスペースを見る`
- Avoid: `品質スコア`, `エンゲージメントスコア`, `いいね予測`, `効果がある`, or any copy that
  treats observational associations as causal instructions.

## Decided by user

- The first content viewport contains only the approved title.
- Subsequent content is separated into scroll chapters and revealed on entry.
- The homepage visual must show the actual operational workspace.
- The homepage navbar uses one research-page action rather than the previous three anchors.
- A dedicated `/research` page explains the complete current research story.
