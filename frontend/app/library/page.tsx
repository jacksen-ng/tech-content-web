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
    <main className="app-page-scroll">
      <div className="app-page-inner">
        <header className="grid grid-cols-[1fr_360px] items-end gap-16">
          <div>
            <div className="app-page-eyebrow">EDITORIAL SOURCES</div>
            <h1 className="app-page-title">ライブラリ</h1>
          </div>
          <p className="app-page-description">
            AI コーディング記事を書くときに参照できる、公式ブログとドキュメントのコレクションです。
          </p>
        </header>

        {error && (
          <div className="mt-8 rounded-2xl border border-app-line bg-white p-5 text-sm text-ink-muted shadow-sm">
            {error}
          </div>
        )}

        <div className="mt-16 grid grid-cols-3 gap-5 border-t border-app-line pt-8">
          {publishers === null && !error
            ? ['anthropic', 'openai', 'google'].map((k, index) => (
                <SourceColumn
                  key={k}
                  position={index + 1}
                  publisherKey={k}
                  displayName=""
                  caption={CAPTIONS[k] || ''}
                  postCount={0}
                />
              ))
            : publishers?.map((p, index) => (
                <SourceColumn
                  key={p.key}
                  position={index + 1}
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
