'use client'

import { Button } from '@/components/ui/Button'

interface PromptCardProps {
  title: string
  description: string
  promptExample: string
}

export function PromptCard({ title, description, promptExample }: PromptCardProps) {
  return (
    <article className="rounded-md border border-ink-border p-6 flex flex-col space-y-4">
      <header className="space-y-1">
        <h2 className="text-lg font-medium text-ink-text">{title}</h2>
        <p className="text-sm text-ink-muted">{description}</p>
      </header>

      <div className="rounded-md border border-ink-border bg-ink-sidebar px-4 py-3 text-sm text-ink-muted">
        {promptExample}
      </div>

      <div className="flex justify-end">
        <Button variant="outline" onClick={() => {}}>
          コピー
        </Button>
      </div>
    </article>
  )
}
