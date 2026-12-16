'use client'

import type { ChatSource } from '@/lib/types'
import { ArticleMarkdown } from './ArticleMarkdown'
import { SourcesList } from './SourcesList'

interface DraftPreviewProps {
  output: string
  sources?: ChatSource[]
}

export function DraftPreview({ output, sources = [] }: DraftPreviewProps) {
  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="markdown-body text-ink-text/90 leading-relaxed">
        <ArticleMarkdown>{output}</ArticleMarkdown>
      </div>
      <SourcesList sources={sources} />
    </div>
  )
}
