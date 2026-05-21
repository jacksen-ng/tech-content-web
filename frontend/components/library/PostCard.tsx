'use client'

import type { PostSummary } from '@/lib/types'

interface PostCardProps {
  post: PostSummary
}

export function PostCard({ post }: PostCardProps) {
  return (
    <a
      href={post.url}
      target="_blank"
      rel="noopener noreferrer"
      className="block rounded-md border border-ink-border p-5 transition hover:border-ink-accent hover:bg-ink-sidebar"
    >
      <div className="text-[10px] font-medium tracking-wide text-ink-muted">
        {post.source}
      </div>
      <h3 className="mt-2 text-sm font-medium leading-snug text-ink-text">
        {post.title}
      </h3>
      <div className="mt-3 text-[11px] text-ink-muted">
        {formatRelativeJa(post.scraped_at)}
      </div>
    </a>
  )
}

function formatRelativeJa(iso: string): string {
  const then = new Date(iso).getTime()
  if (Number.isNaN(then)) return ''
  const diffSec = (Date.now() - then) / 1000
  if (diffSec < 60) return 'たった今'
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)} 分前`
  if (diffSec < 86400) return `${Math.floor(diffSec / 3600)} 時間前`
  const days = Math.floor(diffSec / 86400)
  if (days < 30) return `${days} 日前`
  const months = Math.floor(days / 30)
  if (months < 12) return `${months} ヶ月前`
  return `${Math.floor(months / 12)} 年前`
}
