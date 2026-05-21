'use client'

import { useEffect, useState } from 'react'
import { SourceColumn } from '@/components/library/SourceColumn'
import { getLibrarySources } from '@/lib/api'
import type { PublisherSummary } from '@/lib/types'

const CAPTIONS: Record<string, string> = {
  anthropic: 'Anthropic 公式ブログと Claude Code のドキュメント。',
  openai: 'OpenAI Codex のドキュメントとサンプル。',
  google: 'Google Developers と Google Open Source の最新記事。',
}

export default function LibraryPage() {
  const [publishers, setPublishers] = useState<PublisherSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    getLibrarySources()
      .then((result) => {
        if (!cancelled) setPublishers(result)
      })
      .catch((e) => {
        if (!cancelled) setError(e instanceof Error ? e.message : 'load failed')
      })
    return () => {
      cancelled = true
    }
  }, [])

  return (
    <main className="flex-1 overflow-y-auto bg-white px-12 py-10">
      <div className="max-w-6xl mx-auto space-y-10">
        <header className="space-y-2">
          <h1 className="text-2xl font-medium tracking-tight">ライブラリ</h1>
          <p className="text-sm text-ink-muted">
            技術記事の執筆を参考にできる公式ブログのコレクション。
          </p>
        </header>

        {error && (
          <div className="rounded-md border border-ink-border bg-ink-sidebar p-4 text-sm text-ink-muted">
            {error}
          </div>
        )}

        <div className="grid grid-cols-3 gap-8">
          {publishers === null && !error
            ? ['anthropic', 'openai', 'google'].map((k) => (
                <SourceColumn
                  key={k}
                  publisherKey={k}
                  displayName=""
                  caption={CAPTIONS[k] || ''}
                  postCount={0}
                />
              ))
            : publishers?.map((p) => (
                <SourceColumn
                  key={p.key}
                  publisherKey={p.key}
                  displayName={p.display_name}
                  caption={CAPTIONS[p.key] || ''}
                  postCount={p.post_count}
                />
              ))}
        </div>
      </div>
    </main>
  )
}
