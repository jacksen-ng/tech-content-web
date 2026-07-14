# Design — Apple-inspired homepage

All user-facing copy stays Japanese. No emoji are used; icons come from `lucide-react`.

## Design principles
- **Quiet confidence:** warm white surfaces, charcoal text, restrained indigo accents, and no heavy
  visual noise.
- **Product first:** the main visual is a simplified workspace preview, not a decorative stock image.
- **Editorial scale:** large display type and generous whitespace explain one idea per viewport.
- **Subtle depth:** translucent navigation, soft radial light, hairline borders, and low-opacity shadows.
- **Motion with purpose:** short entrance and hover transitions only, with reduced-motion support.

## Flows

```mermaid
flowchart TD
  A["Homepage /"] --> B["Understand the AI-coding focus"]
  B --> C["See the guided writing workspace preview"]
  C --> D["Compare the two writing paths"]
  D --> E["Understand the research rationale"]
  E --> F["Open /workspace"]
  A --> F
  F --> G["Existing guided-writing flow"]
```

## Homepage layout

### Floating navigation
- A centered, translucent capsule sits above the hero with a compact brand mark, anchor links for
  `特徴`, `使い方`, and `研究背景`, plus the primary action `記事を書き始める`.
- The brand links to `/`. The primary action links to `/workspace`.
- The surface uses a warm-white translucent fill, blur, a hairline border, and a restrained shadow.

### Hero
- An eyebrow establishes specialization: `AI コーディング記事のための執筆支援`.
- Main copy: `AI コーディングの経験を、読まれる技術記事へ。`
- Supporting copy explains that vague ideas or existing drafts become defensible structures while the
  author's voice is preserved.
- Primary action: `記事を書き始める`.
- Secondary action: `仕組みを見る`, scrolling to the product explanation.
- A large product preview beneath the copy echoes the real two-column workspace with a guided brief
  on the left and Markdown draft on the right. It must look illustrative, not claim to be a live state.

### Specialization section
- Label: `AI コーディングに特化`.
- Heading: `汎用的な文章生成ではなく、技術記事を組み立てるために。`
- Three qualitative principles:
  - `テーマを絞る` — turn fragments into a focused AI-coding topic.
  - `構成を組み立てる` — confirm the brief and outline before drafting.
  - `書き手の声を残す` — improve clarity without flattening the author's perspective.
- No scores, percentages, rankings, or performance-prediction claims appear.

### Workflow section
- Label: `2つの書き方`.
- Heading: `今ある場所から、迷わず始められます。`
- Two large cards describe `新しく記事を作る` and `既存の記事を改善`.
- A horizontal step rail communicates `ブリーフ → 構成案 → Markdown` for generation and
  `分析 → 改善方針 → Markdown` for improvement.

### Research rationale section
- A dark-charcoal inset panel provides one controlled contrast moment within the light page.
- Label: `研究としての設計`.
- Heading: `「AIが書く」だけでは終わらせない。`
- Copy states that the experience is designed around multiple dimensions of article quality and the
  needs of AI-coding readers, without naming or choosing the unsettled Performance-Prediction axis.
- Supporting items are qualitative: `読者への適合`, `内容の根拠`, `書き手らしさ`.

### Final call to action and footer
- Heading: `白紙でも、書きかけでも。次の記事を始めよう。`
- Action: `ワークスペースを開く`.
- Footer repeats the brand, a concise specialization statement, and links to the existing library and
  style guide. No fake company, pricing, legal, or testimonial links are added.

## Application shell
- `/` renders the homepage without the existing fixed-height application shell or application navbar.
- `/workspace`, `/library`, `/style-guide`, and `/slide` retain the full-height application shell.
- Application navbar tabs become `ワークスペース` → `/workspace`, `ライブラリ` → `/library`, and
  `スタイルガイド` → `/style-guide`.
- The application brand links to `/` and remains visually subordinate to the writing tools.

## Visual tokens
- Page background: warm near-white rather than pure white.
- Primary text: near-black charcoal; secondary text: neutral gray.
- Accent: the existing indigo family, softened for background glows and focus states.
- Corners: 18–28px for major homepage panels; capsule radius only for navigation, tags, and actions.
- Shadows: broad, low-opacity ambient shadows rather than sharp card shadows.
- Typography: existing system and Inter-style fallbacks; no remote font or package is added.
- Dividers: low-contrast hairlines; cards are separated mainly through spacing and surface tone.

## States and accessibility
- Homepage has no loading or empty state because its content is static.
- Navigation and calls to action have visible hover and keyboard-focus states.
- All decorative graphics are CSS-based and ignored by assistive technology.
- Heading order is semantic, links have explicit text, and foreground/background contrast remains clear.
- Motion is disabled or reduced under `prefers-reduced-motion`.

## Decided by user
- Use the assistant-designed white Apple-inspired direction.
- The assistant may decide the detailed page composition, visual hierarchy, copy, and motion behavior.
