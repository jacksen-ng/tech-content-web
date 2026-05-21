import { PromptCard } from '@/components/style-guide/PromptCard'

const PROMPTS = Array.from({ length: 6 }, (_, i) => ({
  title: `プロンプトパターン ${i + 1}`,
  description: '説明の準備中。',
  promptExample: 'プロンプトの例は準備中です。',
}))

export default function StyleGuidePage() {
  return (
    <main className="flex-1 overflow-y-auto bg-white px-12 py-10">
      <div className="max-w-5xl mx-auto space-y-10">
        <header className="space-y-2">
          <h1 className="text-2xl font-medium tracking-tight">スタイルガイド</h1>
          <p className="text-sm text-ink-muted">
            AI に技術記事を書かせるためのプロンプトパターン集。
          </p>
        </header>

        <div className="grid grid-cols-2 gap-6">
          {PROMPTS.map((p, idx) => (
            <PromptCard
              key={idx}
              title={p.title}
              description={p.description}
              promptExample={p.promptExample}
            />
          ))}
        </div>
      </div>
    </main>
  )
}
