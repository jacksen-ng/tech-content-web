'use client'

import { ArrowLeft, ArrowRight, BarChart3, BookOpenText, Layers3, Presentation, Route, Target, Workflow } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'

type SlideKind = 'title' | 'bullets' | 'analysis' | 'system' | 'workflow' | 'closing'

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
    title: 'AIコーディング領域における技術記事のエンゲージメント要因分析と執筆支援システム',
    subtitle: 'Qiita記事の分析から、生成AIによる執筆支援へ',
    body: 'AIコーディング・Vibe Codingに関する技術記事を対象に、コミュニティ反応に影響する要因を分析し、その知見を執筆支援システムへ接続する。',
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
    ],
    kind: 'bullets',
  },
  {
    eyebrow: '分析設計',
    title: '階層的重回帰分析により、外的要因と記事特徴の寄与を分けて評価する',
    subtitle: '分析結果は今後の検証対象であり、この発表では研究設計と提案システムを中心に示す。',
    kind: 'analysis',
  },
  {
    eyebrow: '期待される知見',
    title: '反応を得やすい記事構成や表現の特徴を整理する',
    bullets: [
      'AIコーディング領域の記事において、読者に届きやすい構成を検討する。',
      '技術者が持つ知識や経験を、より多くの人が共有・活用できる形に整える。',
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
    items: ['著者のフォロワー数', '記事公開時期', '投稿プラットフォーム上の文脈'],
  },
  {
    label: '記事特徴',
    icon: Layers3,
    items: ['見出し数', 'コードブロック数', '画像数', '記事構成'],
  },
  {
    label: '目的変数',
    icon: BarChart3,
    items: ['Qiitaの「いいね数」', 'コミュニティ反応の指標として扱う'],
  },
]

const workflowSteps = [
  { label: 'アイデア / メモ', detail: '経験・エラー・試したこと' },
  { label: 'ブリーフ候補', detail: '読者・目的・問題・解決' },
  { label: '構成案', detail: '見出しと流れを確認' },
  { label: 'Markdown下書き', detail: '記事本文を生成' },
  { label: '編集・再生成', detail: '著者の声に合わせて調整' },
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
    system: Target,
    workflow: Workflow,
    closing: Presentation,
  }[kind]

  return (
    <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-lg border border-ink-border bg-ink-surface text-accent">
      <Icon size={30} />
    </div>
  )
}
