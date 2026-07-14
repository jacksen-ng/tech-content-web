import { Layers3 } from 'lucide-react'

const PREVIEW_LABELS = ['ブリーフ設計', '構成パターン', '改善の観点']

export default function StyleGuidePage() {
  return (
    <main className="app-page-scroll">
      <div className="app-page-inner">
        <header className="grid grid-cols-[1fr_360px] items-end gap-16">
          <div>
            <div className="app-page-eyebrow">WRITING SYSTEM</div>
            <h1 className="app-page-title">スタイルガイド</h1>
          </div>
          <p className="app-page-description">
            AI コーディング記事を組み立てるための、再利用できる考え方と執筆パターンをまとめます。
          </p>
        </header>

        <section className="relative mt-16 overflow-hidden rounded-[28px] border border-app-line bg-white p-12 shadow-app-panel">
          <div className="absolute -right-32 -top-40 h-96 w-96 rounded-full bg-[radial-gradient(circle,rgba(115,106,225,0.16),transparent_68%)]" aria-hidden="true" />
          <div className="relative max-w-2xl">
            <div className="grid h-14 w-14 place-items-center rounded-2xl border border-app-line bg-ink-surface text-ink-text shadow-sm">
              <Layers3 size={24} />
            </div>
            <div className="app-page-eyebrow mt-12">IN PREPARATION</div>
            <h2 className="mt-4 text-3xl font-semibold tracking-[-0.045em] text-ink-text">
              執筆パターンを準備しています
            </h2>
            <p className="mt-5 max-w-xl text-sm leading-[2] text-ink-muted">
              ブリーフの作り方、構成を決めるときの判断、具体例の置き方、改善時の見直し方を、AI コーディング記事に特化して整理しています。
            </p>
            <div className="mt-10 flex flex-wrap gap-2">
              {PREVIEW_LABELS.map((label) => (
                <span key={label} className="rounded-full border border-app-line bg-ink-surface px-4 py-2 text-xs font-medium text-ink-muted">
                  {label}
                </span>
              ))}
            </div>
          </div>
        </section>
      </div>
    </main>
  )
}
