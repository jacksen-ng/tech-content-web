'use client'

import { useEffect, useState } from 'react'
import { getLibraryPosts } from '@/lib/api'
import type { PostSummary } from '@/lib/types'
import { EmptySourceCard } from './EmptySourceCard'
import { PostCard } from './PostCard'

interface SourceColumnProps {
  publisherKey: string
  displayName: string
  caption: string
  postCount: number
}

const PAGE_SIZE = 20

export function SourceColumn({
  publisherKey,
  displayName,
  caption,
  postCount,
}: SourceColumnProps) {
  const [posts, setPosts] = useState<PostSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    getLibraryPosts(publisherKey, { limit: PAGE_SIZE })
      .then((result) => {
        if (!cancelled) setPosts(result.posts)
      })
      .catch((e) => {
        if (!cancelled) setError(e instanceof Error ? e.message : 'load failed')
      })
    return () => {
      cancelled = true
    }
  }, [publisherKey])

  return (
    <section className="flex flex-col space-y-6">
      <header className="space-y-1">
        <div className="flex items-baseline justify-between">
          <h2 className="text-base font-medium text-ink-text">{displayName}</h2>
          <span className="text-xs text-ink-muted">{postCount} 件</span>
        </div>
        <p className="text-xs text-ink-muted">{caption}</p>
      </header>

      <div className="space-y-3">
        {error && (
          <div className="rounded-md border border-ink-border bg-ink-sidebar p-4 text-xs text-ink-muted">
            {error}
          </div>
        )}
        {!error && posts === null && (
          <>
            <EmptySourceCard />
            <EmptySourceCard />
          </>
        )}
        {posts && posts.length === 0 && (
          <div className="rounded-md border border-ink-border p-4 text-xs text-ink-muted">
            コンテンツがまだありません。
          </div>
        )}
        {posts && posts.map((p) => <PostCard key={`${p.source}/${p.slug}`} post={p} />)}
      </div>
    </section>
  )
}
