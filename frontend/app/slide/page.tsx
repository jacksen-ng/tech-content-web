'use client'

import { ArrowLeft, ArrowRight, BarChart3, BookOpenText, CircleHelp, Layers3, ListTree, MessageSquareText, Presentation, Route, Target, Users, Workflow } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'

type SlideKind = 'title' | 'bullets' | 'analysis' | 'decomposition' | 'breakdown' | 'unexplained' | 'system' | 'workflow' | 'experiment' | 'evaluation' | 'voices' | 'closing'

type Slide = {
  eyebrow: string
  title: string
  subtitle?: string
  body?: string
  bullets?: string[]
  kind: SlideKind
}

const slides: Slide[] = [
  {
    eyebrow: '研究テーマ',
    title: 'AIコーディング記事のコミュニティ反応分析と執筆支援',
    subtitle: 'Qiita記事の分析から、生成AIによる執筆支援と読者評価へ',
    body: 'AIコーディング・Vibe Codingに関する技術記事を対象に、コミュニティ反応に影響する要因を分析し、その知見を執筆支援システムへ接続する。さらに、システムで書いた記事を読者に評価してもらい、効果を確かめる。',
    kind: 'title',
  },
  {
    eyebrow: '背景',
    title: '生成AI・AIコーディング記事は急速に増加している',
    bullets: [
      'Qiita や Zenn などで、生成AIやAIコーディングに関する記事が増えている。',
      '内容が充実していて実務への応用価値が高い記事でも、多くの「いいね」を得るとは限らない。',
      '一方で、比較的簡潔な記事が高い反応を得るケースも見られる。',
    ],
    kind: 'bullets',
  },
  {
    eyebrow: '問題意識',
    title: '記事への反応は、内容だけでは説明しきれない可能性がある',
    bullets: [
      '記事構成、著者の影響力、視覚的要素など、複数の要因が関係している可能性がある。',
      'AIコーディング領域では、従来のプログラミング記事とは異なる情報共有の特徴がある可能性がある。',
      'どのような要因がコミュニティ反応に影響するのかを明らかにする必要がある。',
    ],
    kind: 'bullets',
  },
  {
    eyebrow: '研究目的',
    title: 'AIコーディング関連記事の「いいね数」に影響する要因を分析する',
    bullets: [
      'Qiitaに投稿されたAIコーディング・Vibe Coding関連の記事を対象にする。',
      '外的要因と記事内容特徴が「いいね数」に与える影響を検討する。',
      '得られた知見を、生成AIを活用した技術記事執筆支援システムへ接続する。',
      '執筆支援システムで書いた記事と、一般的な生成AIで書いた記事を、読者による評価で比較する。',
    ],
    kind: 'bullets',
  },
  {
    eyebrow: '分析設計',
    title: '階層的重回帰分析により、外的要因と記事特徴の寄与を分けて評価する',
    subtitle: '1,000件のQiita記事に対する分析結果を、続くスライドで示す。',
    kind: 'analysis',
  },
  {
    eyebrow: '分析結果',
    title: '外的要因が20.7%、内容構造がさらに7.1%を説明する',
    subtitle: '階層的重回帰(n = 1,000、目的変数 log(1 + いいね数))',
    kind: 'decomposition',
  },
  {
    eyebrow: '分析結果',
    title: '外的要因の中心はフォロワー数、内容構造の中心は本文長',
    subtitle: 'LMG法(投入順序に対して平均した増分R²)による相対重要度分解。割合は各ブロック内で合計100%。',
    kind: 'breakdown',
  },
  {
    eyebrow: '分析結果',
    title: '残りの72.2%は、未測定の要因と偶然が占める',
    subtitle: '未説明部分は数値で分解できないため、候補となる要因を仮説として示す。',
    kind: 'unexplained',
  },
  {
    eyebrow: '知見の活用',
    title: '分析で得られた知見を、執筆支援の設計に反映する',
    bullets: [
      '本文の充実、画像、見出し構成といった内容要素が、読者の反応と関連することを踏まえて支援する。',
      'フォロワー数など外的要因の影響が大きいことを前提に、内容改善の効果を誇張せずに伝える。',
      '分析知見を、単なる自動生成ではなく、執筆判断を支援する仕組みに反映する。',
    ],
    kind: 'bullets',
  },
  {
    eyebrow: '提案',
    title: '生成AIを用いた技術記事執筆支援システム',
    subtitle: 'AIコーディング・Vibe Coding向け',
    body: '対象は、中級者からシニアのソフトウェアエンジニア。断片的な経験やメモを、読者に伝わる記事構造へ変換することを支援する。',
    kind: 'system',
  },
  {
    eyebrow: 'システム概要',
    title: 'アイデアからMarkdown下書きまでを段階的に支援する',
    subtitle: 'ユーザーは自由入力だけに頼らず、ブリーフ候補、構成案、編集の流れで記事化を進める。',
    kind: 'workflow',
  },
  {
    eyebrow: '評価実験',
    title: '支援システムの記事と、生成AIに一文で依頼した記事を読み比べる',
    subtitle: '読者30人が、3つのテーマについて1本ずつ読み、両方の書き方の記事を必ず読む。',
    kind: 'experiment',
  },
  {
    eyebrow: '評価実験の結果',
    title: '読者の評価に、はっきりした差は見られなかった',
    subtitle: '30人の平均。どの指標も差は小さく、統計的に意味のある差はない。',
    kind: 'evaluation',
  },
  {
    eyebrow: '読者の声',
    title: '本システムは「見やすさ」、生成AIは「短さ」が評価された',
    subtitle: '自由記述の主な感想（要約）',
    kind: 'voices',
  },
  {
    eyebrow: '研究の意義',
    title: '分析知見と生成AI支援を接続し、技術知識の共有を後押しする',
    bullets: [
      'AIコーディング領域に特化した記事評価・共有の特徴を整理する。',
      '実務経験を記事として公開しやすくする支援システムを提案する。',
      '技術者の知識や経験が、より多くの読者に届く状態を目指す。',
    ],
    kind: 'closing',
  },
]

const analysisGroups = [
  {
    label: '外的要因',
    icon: Target,
    items: ['著者のフォロワー数', '記事経過日数', '投稿時間帯・曜日'],
  },
  {
    label: '記事特徴',
    icon: Layers3,
    items: ['本文長', '見出し数', 'コードブロック数', '画像数', '外部リンク数・タグ数'],
  },
  {
    label: '目的変数',
    icon: BarChart3,
    items: ['Qiitaの「いいね数」', 'log(1 + いいね数)として分析', 'コミュニティ反応の指標として扱う'],
  },
]

type DecompositionSegment = {
  label: string
  value: number
  detail: string
  color: string
  textColor: string
  subject?: boolean
}

const decompositionSegments: DecompositionSegment[] = [
  {
    label: '外的要因',
    value: 20.7,
    detail: 'フォロワー数・記事経過日数・投稿時間帯・曜日',
    color: '#2563EB',
    textColor: '#FFFFFF',
  },
  {
    label: '内容構造の追加寄与',
    value: 7.1,
    detail: '本文長・見出し・コード・画像・外部リンク・タグ',
    color: '#0F766E',
    textColor: '#FFFFFF',
  },
  {
    label: '未説明部分',
    value: 72.2,
    detail: '未測定の要因・モデル外の関係・ランダムな変動',
    color: '#94A3B8',
    textColor: '#0F172A',
    subject: true,
  },
]

type BreakdownRow = {
  label: string
  share: number
  note?: string
  negative?: boolean
}

const breakdownGroups: { heading: string; color: string; rows: BreakdownRow[] }[] = [
  {
    heading: '外的要因 20.7% の内訳',
    color: '#2563EB',
    rows: [
      { label: 'フォロワー数', share: 66.9 },
      { label: '記事経過日数', share: 25.9 },
      { label: '曜日', share: 4.8, note: '有意でない' },
      { label: '投稿時間帯', share: 2.4, note: '有意でない' },
    ],
  },
  {
    heading: '内容構造の追加寄与 7.1% の内訳',
    color: '#0F766E',
    rows: [
      { label: '本文長', share: 45.7 },
      { label: '画像数', share: 21.8 },
      { label: '見出し数', share: 17.2 },
      { label: 'コードブロック数', share: 8.6, negative: true },
      { label: 'タグ数', share: 5.1, note: '有意でない' },
      { label: '外部リンク数', share: 1.6, note: '有意でない' },
    ],
  },
]

const unexplainedHypotheses = [
  { label: '未測定の内容品質', detail: '構造では捉えられない記事の質・著者の執筆スキル' },
  { label: '拡散のダイナミクス', detail: '初期拡散・共有は媒介変数問題を避けるため設計上除外' },
  { label: 'モデル外の関係', detail: '線形モデルで捉えられない非線形・交互作用' },
  { label: 'ランダムな変動', detail: '偶然によるばらつき' },
]

const workflowSteps = [
  { label: 'アイデア / メモ', detail: '経験・エラー・試したこと' },
  { label: 'ブリーフ候補', detail: '読者・目的・問題・解決' },
  { label: '構成案', detail: '見出しと流れを確認' },
  { label: 'Markdown下書き', detail: '記事本文を生成' },
  { label: '編集・再生成', detail: '著者の声に合わせて調整' },
]

const methodColors = {
  system: '#2563EB',
  gpt: '#0F766E',
}

const experimentConditions = [
  {
    label: '本システム',
    color: methodColors.system,
    detail: 'タイトルを入力し、構成案と見出しを含む約600字の記事を生成',
    model: 'モデル：GPT-6 Luna',
  },
  {
    label: '一般的な生成AI',
    color: methodColors.gpt,
    detail: '「〜というテーマで、700字以内の記事を書いてください」と一文で依頼',
    model: 'モデル：GPT-6 Luna（同じモデル）',
  },
]

const experimentFacts = [
  { label: 'テーマ', detail: '考え方を扱う3テーマ（コードなし）' },
  { label: '読者', detail: '30人（2つのフォームに15人ずつ）' },
  { label: '評価', detail: '分かりやすさ・自分でも試せるか・良い記事か（5段階）、理解度テスト、一番良かった記事' },
]

const evaluationMetrics = [
  { label: '分かりやすさ', scale: '5段階', max: 5, system: 3.44, gpt: 3.44 },
  { label: '自分でも試せる', scale: '5段階', max: 5, system: 3.33, gpt: 3.24 },
  { label: '良い記事', scale: '5段階', max: 5, system: 3.49, gpt: 3.36 },
  { label: '理解度テスト', scale: '2問中の正答数', max: 2, system: 1.51, gpt: 1.6 },
]

const bestArticle = { system: 13, total: 30, expected: 15 }

const readerVoices = [
  {
    label: '本システム',
    color: methodColors.system,
    good: ['見出しや箇条書きで見やすい', '要点ごとに分かれている'],
    concern: ['少し長い', '具体例が少ない'],
  },
  {
    label: '一般的な生成AI',
    color: methodColors.gpt,
    good: ['短くて端的', '最後まで読みやすい'],
    concern: ['見出しがなく、文字が続いて読みにくい'],
  },
]

export default function SlidePage() {
  const [index, setIndex] = useState(0)
  const slide = slides[index]
  const pageLabel = useMemo(() => {
    return `${String(index + 1).padStart(2, '0')} / ${String(slides.length).padStart(2, '0')}`
  }, [index])

  const goPrev = () => setIndex((current) => Math.max(0, current - 1))
  const goNext = () => setIndex((current) => Math.min(slides.length - 1, current + 1))
  const goFirst = () => setIndex(0)

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'ArrowRight') {
        setIndex((current) => Math.min(slides.length - 1, current + 1))
      }
      if (event.key === 'ArrowLeft') {
        setIndex((current) => Math.max(0, current - 1))
      }
      if (event.key === 'Home') {
        setIndex(0)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])

  return (
    <main className="flex min-w-0 flex-1 flex-col overflow-hidden rounded-[22px] border border-white/80 bg-white/35 shadow-app-panel">
      <div className="mx-4 mt-4 flex items-center justify-between rounded-2xl border border-app-line bg-white/80 px-5 py-3 shadow-sm backdrop-blur-sm">
        <div className="flex items-center gap-2 text-sm font-semibold text-ink-text">
          <Presentation size={17} className="text-accent" />
          <span>発表スライド</span>
        </div>
        <div className="text-xs font-medium text-ink-muted">{pageLabel}</div>
      </div>

      <section className="flex min-h-0 flex-1 items-center justify-center overflow-auto px-8 py-5">
        <article className="flex min-h-[560px] w-full max-w-6xl flex-col rounded-[24px] border border-white/90 bg-white p-9 shadow-[0_24px_70px_rgba(34,34,31,0.1)] ring-1 ring-black/[0.05]">
          <div className="flex items-start justify-between gap-8">
            <div className="max-w-5xl">
              <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-accent/20 bg-accent-soft px-3 py-1 text-xs font-semibold text-accent">
                {slide.eyebrow}
              </div>
              <h2 className="text-3xl font-semibold leading-tight tracking-normal text-ink-text">
                {slide.title}
              </h2>
              {slide.subtitle && (
                <p className="mt-3 max-w-3xl text-base leading-relaxed text-ink-muted">
                  {slide.subtitle}
                </p>
              )}
            </div>
            <SlideIcon kind={slide.kind} />
          </div>

          <div className="mt-12">
            <SlideContent slide={slide} />
          </div>
        </article>
      </section>

      <footer className="mx-4 mb-4 flex items-center justify-between rounded-2xl border border-app-line bg-white/80 px-5 py-3 shadow-sm backdrop-blur-sm">
        <button
          type="button"
          onClick={goFirst}
          disabled={index === 0}
          className="rounded-full border border-app-line bg-white px-4 py-2 text-xs font-medium text-ink-text shadow-sm transition-colors hover:bg-ink-surface disabled:cursor-not-allowed disabled:opacity-40"
        >
          最初へ
        </button>
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={goPrev}
            disabled={index === 0}
            className="inline-flex items-center gap-1.5 rounded-full border border-app-line bg-white px-4 py-2 text-sm font-medium text-ink-text shadow-sm transition-colors hover:bg-ink-surface disabled:cursor-not-allowed disabled:opacity-40"
          >
            <ArrowLeft size={16} />
            戻る
          </button>
          <button
            type="button"
            onClick={goNext}
            disabled={index === slides.length - 1}
            className="inline-flex items-center gap-1.5 rounded-full bg-ink-text px-5 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-black disabled:cursor-not-allowed disabled:bg-ink-muted disabled:opacity-50"
          >
            次へ
            <ArrowRight size={16} />
          </button>
        </div>
      </footer>
    </main>
  )
}

function SlideContent({ slide }: { slide: Slide }) {
  if (slide.kind === 'analysis') {
    return (
      <div className="grid grid-cols-3 gap-4">
        {analysisGroups.map((group) => {
          const Icon = group.icon
          return (
            <section key={group.label} className="rounded-lg border border-ink-border bg-ink-surface p-5">
              <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-ink-text">
                <Icon size={18} className="text-accent" />
                {group.label}
              </div>
              <ul className="space-y-3 text-sm leading-relaxed text-ink-muted">
                {group.items.map((item) => (
                  <li key={item} className="border-l-2 border-accent/30 pl-3">
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </section>
          )
        })}
      </div>
    )
  }

  if (slide.kind === 'decomposition') {
    const middle = decompositionSegments[1]
    const middleCenter = decompositionSegments[0].value + middle.value / 2
    return (
      <div className="space-y-7">
        <div className="relative pt-12">
          <div
            className="absolute top-0 flex -translate-x-1/2 flex-col items-center"
            style={{ left: `${middleCenter}%` }}
          >
            <span className="whitespace-nowrap text-sm font-semibold" style={{ color: middle.color }}>
              {middle.label} {middle.value}%
            </span>
            <span className="mt-1 h-5 w-px" style={{ backgroundColor: middle.color }} />
          </div>
          <div className="flex h-28 w-full overflow-hidden rounded-xl">
            {decompositionSegments.map((segment) => (
              <div
                key={segment.label}
                className="flex flex-col items-center justify-center"
                style={{ width: `${segment.value}%`, backgroundColor: segment.color }}
              >
                {segment.value >= 15 && (
                  <>
                    <span className="text-base font-semibold" style={{ color: segment.textColor }}>
                      {segment.label}
                    </span>
                    <span className="mt-1 text-2xl font-semibold" style={{ color: segment.textColor }}>
                      {segment.value}%
                    </span>
                  </>
                )}
              </div>
            ))}
          </div>
        </div>
        <div className="space-y-2">
          {decompositionSegments.map((segment) => (
            <div key={segment.label} className="flex items-center gap-2.5 text-sm text-ink-muted">
              <span className="h-3 w-3 shrink-0 rounded-sm" style={{ backgroundColor: segment.color }} />
              <span>
                {segment.label}：{segment.detail}
              </span>
            </div>
          ))}
        </div>
        <div className="space-y-1 text-xs leading-relaxed text-ink-muted">
          <p>注：観察データに基づく関連の分解であり、因果効果を示すものではない。</p>
          <p>参考：同一手法の既存研究(pythonタグ)では未説明部分は約89%。</p>
        </div>
      </div>
    )
  }

  if (slide.kind === 'breakdown') {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-10">
          {breakdownGroups.map((group) => (
            <section key={group.heading}>
              <h3 className="text-sm font-semibold text-ink-text">{group.heading}</h3>
              <div className="mt-5 space-y-3.5">
                {group.rows.map((row) => (
                  <div key={row.label} className="grid grid-cols-[128px_1fr] items-center gap-3">
                    <span className={`text-sm ${row.note ? 'text-ink-muted' : 'text-ink-text'}`}>
                      {row.label}
                    </span>
                    <div className="flex items-center gap-2.5">
                      <div className="h-4 flex-1 overflow-hidden rounded-full bg-ink-surface">
                        <div
                          className="h-full rounded-full"
                          style={{ width: `${row.share}%`, backgroundColor: row.note ? '#94A3B8' : group.color }}
                        />
                      </div>
                      <span className={`w-12 shrink-0 text-right text-sm font-semibold ${row.note ? 'text-ink-muted' : 'text-ink-text'}`}>
                        {row.share}%
                      </span>
                      <span className="w-16 shrink-0 text-xs">
                        {row.note && <span className="text-ink-muted">{row.note}</span>}
                        {row.negative && <span className="font-semibold text-[#DC2626]">負の関連</span>}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
        <p className="text-xs leading-relaxed text-ink-muted">
          注：割合は各ブロックの説明分散に占める大きさであり、関連の向きは含まない。
        </p>
      </div>
    )
  }

  if (slide.kind === 'unexplained') {
    return (
      <div className="space-y-7">
        <div className="flex h-16 w-full overflow-hidden rounded-xl">
          {decompositionSegments.map((segment) => {
            const isSubject = Boolean(segment.subject)
            return (
              <div
                key={segment.label}
                className="flex items-center justify-center"
                style={{ width: `${segment.value}%`, backgroundColor: segment.color, opacity: isSubject ? 1 : 0.35 }}
              >
                {isSubject ? (
                  <span className="text-base font-semibold" style={{ color: segment.textColor }}>
                    {segment.label} {segment.value}%
                  </span>
                ) : (
                  segment.value >= 15 && (
                    <span className="text-sm text-white">{segment.value}%</span>
                  )
                )}
              </div>
            )
          })}
        </div>
        <div>
          <p className="text-sm font-semibold text-ink-text">仮説・未測定（数値での分解は不可能）</p>
          <div className="mt-4 grid grid-cols-4 gap-4">
            {unexplainedHypotheses.map((hypothesis) => (
              <div key={hypothesis.label} className="rounded-lg border border-dashed border-ink-border bg-ink-surface/60 p-4">
                <h3 className="text-sm font-semibold text-ink-text">{hypothesis.label}</h3>
                <p className="mt-2 text-xs leading-relaxed text-ink-muted">{hypothesis.detail}</p>
              </div>
            ))}
          </div>
        </div>
        <p className="text-xs leading-relaxed text-ink-muted">
          注：枠内は候補要因の仮説であり、大きさや順序は寄与の大きさを意味しない。
        </p>
      </div>
    )
  }

  if (slide.kind === 'workflow') {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-5 gap-3">
          {workflowSteps.map((step, stepIndex) => (
            <section key={step.label} className="relative rounded-lg border border-ink-border bg-ink-surface p-3">
              <div className="mb-3 flex h-7 w-7 items-center justify-center rounded-full bg-ink-text text-xs font-semibold text-white">
                {stepIndex + 1}
              </div>
              <h3 className="text-sm font-semibold text-ink-text">{step.label}</h3>
              <p className="mt-2 text-xs leading-relaxed text-ink-muted">{step.detail}</p>
            </section>
          ))}
        </div>
        <div className="rounded-lg border border-accent/20 bg-accent-soft px-4 py-3 text-sm leading-relaxed text-ink-text">
          現在のアプリでは、内部プロンプトをチャットとして見せず、ユーザーには進行状態と次の判断だけを提示する。
        </div>
      </div>
    )
  }

  if (slide.kind === 'experiment') {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          {experimentConditions.map((condition) => (
            <section
              key={condition.label}
              className="rounded-lg border border-ink-border bg-ink-surface p-6"
              style={{ borderLeft: `4px solid ${condition.color}` }}
            >
              <h3 className="text-lg font-semibold" style={{ color: condition.color }}>{condition.label}</h3>
              <p className="mt-3 text-base leading-relaxed text-ink-text">{condition.detail}</p>
              <p className="mt-3 text-sm text-ink-muted">{condition.model}</p>
            </section>
          ))}
        </div>
        <div className="grid grid-cols-3 gap-4">
          {experimentFacts.map((fact) => (
            <div key={fact.label} className="border-l-2 border-accent/30 pl-4">
              <p className="text-sm font-semibold text-accent">{fact.label}</p>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-text">{fact.detail}</p>
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (slide.kind === 'evaluation') {
    const bars = [
      { key: 'system' as const, label: '本システム', color: methodColors.system },
      { key: 'gpt' as const, label: '一般的な生成AI', color: methodColors.gpt },
    ]
    return (
      <div className="space-y-5">
        <div className="flex items-center gap-6 text-sm text-ink-text">
          {bars.map((bar) => (
            <span key={bar.key} className="inline-flex items-center gap-2">
              <span className="h-3 w-3 rounded-sm" style={{ backgroundColor: bar.color }} />
              {bar.label}
            </span>
          ))}
        </div>
        <div className="space-y-3">
          {evaluationMetrics.map((metric) => (
            <div key={metric.label} className="grid grid-cols-[180px_1fr] items-center gap-4">
              <div>
                <p className="text-base font-semibold text-ink-text">{metric.label}</p>
                <p className="text-xs text-ink-muted">{metric.scale}</p>
              </div>
              <div className="space-y-1">
                {bars.map((bar) => (
                  <div key={bar.key} className="flex items-center gap-3">
                    <div className="h-3.5 flex-1 overflow-hidden rounded-full bg-ink-surface">
                      <div
                        className="h-full rounded-full"
                        style={{ width: `${(metric[bar.key] / metric.max) * 100}%`, backgroundColor: bar.color }}
                      />
                    </div>
                    <span className="w-10 shrink-0 text-right text-sm font-semibold text-ink-text">
                      {metric[bar.key].toFixed(1)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
        <div className="rounded-lg border border-accent/20 bg-accent-soft px-4 py-2.5 text-base leading-relaxed text-ink-text">
          一番良かった記事に本システムを選んだ人：{bestArticle.system}人 / {bestArticle.total}人（ランダムに選んだ場合の期待値は{bestArticle.expected}人）
        </div>
      </div>
    )
  }

  if (slide.kind === 'voices') {
    return (
      <div className="space-y-5">
        <div className="grid grid-cols-2 gap-4">
          {readerVoices.map((voice) => (
            <section
              key={voice.label}
              className="rounded-lg border border-ink-border bg-ink-surface p-5"
              style={{ borderLeft: `4px solid ${voice.color}` }}
            >
              <h3 className="text-lg font-semibold" style={{ color: voice.color }}>{voice.label}</h3>
              <div className="mt-3 grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm font-semibold text-ink-text">良かった点</p>
                  <ul className="mt-2 space-y-1.5 text-base leading-relaxed text-ink-text">
                    {voice.good.map((item) => (
                      <li key={item} className="border-l-2 border-accent/30 pl-3">{item}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <p className="text-sm font-semibold text-ink-text">気になった点</p>
                  <ul className="mt-2 space-y-1.5 text-base leading-relaxed text-ink-muted">
                    {voice.concern.map((item) => (
                      <li key={item} className="border-l-2 border-ink-border pl-3">{item}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </section>
          ))}
        </div>
        <div className="rounded-lg border border-accent/20 bg-accent-soft px-4 py-3 text-base leading-relaxed text-ink-text">
          同じモデルにタイトル以外の情報を与えずに書いたため、内容はほぼ同じになった。見出しによる読みやすさと、長さの負担が打ち消し合ったと考えられる。
        </div>
      </div>
    )
  }

  if (slide.kind === 'system') {
    return (
      <div className="grid grid-cols-[1.1fr_0.9fr] gap-6">
        <div className="rounded-lg border border-ink-border bg-ink-surface p-6">
          <h3 className="text-sm font-semibold text-accent">対象ユーザー</h3>
          <p className="mt-3 text-xl font-semibold text-ink-text">ソフトウェアエンジニア</p>
          <p className="mt-2 text-sm leading-relaxed text-ink-muted">
            中級者からシニアまで。AIコーディングの経験を、読者に伝わる技術記事として整理したい書き手を想定する。
          </p>
        </div>
        <div className="rounded-lg border border-ink-border bg-white p-6">
          <h3 className="text-sm font-semibold text-accent">支援する判断</h3>
          <ul className="mt-3 space-y-3 text-sm leading-relaxed text-ink-muted">
            {['誰に向けて書くか', '何を持ち帰ってもらうか', 'どの順番で説明するか', 'どこにコードや図解を置くか'].map((item) => (
              <li key={item} className="border-l-2 border-accent/30 pl-3">{item}</li>
            ))}
          </ul>
        </div>
      </div>
    )
  }

  if (slide.body && !slide.bullets?.length) {
    return (
      <p className="max-w-4xl text-xl leading-relaxed text-ink-text">
        {slide.body}
      </p>
    )
  }

  const hasSideNote = Boolean(slide.body)

  return (
    <div className={hasSideNote ? 'grid grid-cols-[1fr_280px] gap-8' : 'max-w-5xl'}>
      <ol className="space-y-5 border-l border-ink-border pl-6">
        {(slide.bullets ?? []).map((bullet, bulletIndex) => (
          <li key={bullet} className="grid grid-cols-[44px_1fr] gap-4">
            <span className="pt-0.5 font-display text-sm font-semibold text-accent">
              {String(bulletIndex + 1).padStart(2, '0')}
            </span>
            <span className="text-lg leading-relaxed text-ink-text">{bullet}</span>
          </li>
        ))}
      </ol>
      {hasSideNote && slide.body && (
        <aside className="rounded-lg border border-accent/20 bg-accent-soft p-5 text-sm leading-relaxed text-ink-text">
          {slide.body}
        </aside>
      )}
    </div>
  )
}

function SlideIcon({ kind }: { kind: SlideKind }) {
  const Icon = {
    title: BookOpenText,
    bullets: Route,
    analysis: BarChart3,
    decomposition: BarChart3,
    breakdown: ListTree,
    unexplained: CircleHelp,
    system: Target,
    workflow: Workflow,
    experiment: Users,
    evaluation: BarChart3,
    voices: MessageSquareText,
    closing: Presentation,
  }[kind]

  return (
    <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-lg border border-ink-border bg-ink-surface text-accent">
      <Icon size={30} />
    </div>
  )
}
