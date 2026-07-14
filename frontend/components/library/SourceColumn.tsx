'use client'

import { useEffect, useState } from 'react'
import { getLibraryPosts } from '@/lib/api'
import type { PostSummary } from '@/lib/types'
import { EmptySourceCard } from './EmptySourceCard'
import { PostCard } from './PostCard'

interface SourceColumnProps {
  position: number
  publisherKey: string
  displayName: string
  caption: string
  postCount: number
}

const PAGE_SIZE = 20

export function SourceColumn({
  position,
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
    <section className="flex min-w-0 flex-col">
      <header className="min-h-28">
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="grid h-8 w-8 place-items-center rounded-full border border-app-line bg-white font-sans-latin text-[9px] font-bold text-ink-muted shadow-sm">
              {String(position).padStart(2, '0')}
            </span>
            <h2 className="text-lg font-semibold tracking-tight text-ink-text">
              {displayName || publisherKey}
            </h2>
          </div>
          <span className="rounded-full bg-black/[0.045] px-2.5 py-1 text-[10px] text-ink-muted">{postCount} 件</span>
        </div>
        <p className="mt-4 max-w-xs text-xs leading-relaxed text-ink-muted">{caption}</p>
      </header>

      <div className="mt-5 space-y-3">
        {error && (
          <div className="rounded-2xl border border-app-line bg-white p-5 text-xs leading-relaxed text-ink-muted shadow-sm">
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
          <div className="rounded-2xl border border-dashed border-app-line bg-white/55 p-6 text-xs leading-relaxed text-ink-muted">
            このソースの記事は現在準備中です。
          </div>
        )}
        {posts && posts.map((p) => <PostCard key={`${p.source}/${p.slug}`} post={p} />)}
      </div>
    </section>
  )
}
