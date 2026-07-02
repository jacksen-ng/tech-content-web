# Design — research slide page

User-facing copy stays Japanese. No emoji. Use existing Tailwind theme and lucide-react icons if icons are needed.

## Flows
- User opens `/slide`.
- Slide 1 appears with the research title and short subtitle.
- User advances with the right-arrow key or `次へ`.
- User goes back with the left-arrow key or `戻る`.
- The deck ends on the research contribution and the app's role as a proposed system.

## Layout & states
- Route: `/slide`
- Overall layout:
  - Keep the existing top navbar inherited from `layout.tsx`.
  - Slide content fills the remaining viewport.
  - Use a centered 16:9 presentation surface with a restrained border.
  - Bottom row shows progress such as `03 / 09` and previous/next buttons.
- Slide body:
  - One core message per slide.
  - Large but not decorative heading.
  - 2 to 4 concise numbered points or a structured visual.
  - Avoid long paragraphs copied verbatim from the research background.
- Visual language:
  - White and light zinc surfaces.
  - Black text and existing indigo accent.
  - Small labels, lines, and workflow blocks.
  - Use numbered argument rows for ordinary content slides; avoid dot bullets that visually stick to the text.
  - Use structured cards only for analysis, system, and workflow slides.
  - No gradient hero, no decorative blobs, no stock imagery.
- Responsive minimum:
  - Designed primarily for desktop presentation.
  - On narrower screens, the slide surface can scroll vertically if needed.

## Slide copy
1. **Title**
   - `AIコーディング領域における技術記事のエンゲージメント要因分析と執筆支援システム`
   - `Qiita記事の分析から、生成AIによる執筆支援へ`
2. **研究背景**
   - `生成AI・AIコーディングに関する技術記事が急速に増加`
   - `内容が充実していても、多くの「いいね」を得るとは限らない`
   - `簡潔な記事が高い反応を得るケースもある`
3. **問題意識**
   - `記事評価は内容だけで決まらない可能性がある`
   - `記事構成、著者影響力、視覚的要素などが反応に影響する可能性`
   - `AIコーディング領域には独自の情報共有の特徴がある可能性`
4. **研究目的**
   - `QiitaのAIコーディング・Vibe Coding関連記事を対象にする`
   - `外的要因と記事特徴が「いいね数」に与える影響を分析する`
   - `得られた知見を執筆支援システムに接続する`
5. **分析設計**
   - `階層的重回帰分析`
   - `外的要因: フォロワー数、公開時期など`
   - `記事特徴: 見出し数、コードブロック数、画像数など`
6. **期待される知見**
   - `反応を得やすい記事構成や表現の特徴を整理する`
   - `知識や経験が読者に届きやすい形を検討する`
   - `数値結果は分析後に検証する`
7. **提案システム**
   - `生成AIを用いた技術記事執筆支援システム`
   - `対象: 中級者からシニアのソフトウェアエンジニア`
   - `AIコーディング・Vibe Coding記事に特化`
8. **システム概要**
   - Workflow visual: `アイデア / メモ` → `ブリーフ候補` → `構成案` → `Markdown下書き` → `編集・再生成`
   - `断片的な経験を、公開しやすい記事構造へ変換する`
9. **研究の意義**
   - `技術者の知識や経験を、より多くの人が共有・活用できるようにする`
   - `分析知見と生成AI支援を接続することで、単なる自動生成ではない執筆支援を目指す`

## Copy
- Navigation:
  - `戻る`
  - `次へ`
  - `最初へ`
  - `発表スライド`
- Avoid:
  - `エンゲージメントスコア`
  - `いいね予測`
  - Any invented regression coefficient, p-value, or percentage.

## Decided by user
- The slide page should be generated inside the app and available at `/slide`.
- The presentation should combine the supplied research background with the current app content.
- The design should be appropriate for presenting to a professor tomorrow.
