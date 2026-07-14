'use client'

import { ArrowUpRight } from 'lucide-react'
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
      className="group block rounded-2xl border border-app-line bg-white/85 p-5 shadow-sm transition duration-200 hover:-translate-y-0.5 hover:border-accent/20 hover:bg-white hover:shadow-md"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="text-[9px] font-bold tracking-[0.14em] text-accent uppercase">
          {post.source}
        </div>
        <ArrowUpRight size={14} className="text-ink-muted transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
      </div>
      <h3 className="mt-5 text-sm font-semibold leading-relaxed text-ink-text">
        {post.title}
      </h3>
      <div className="mt-5 border-t border-app-line pt-3 text-[10px] text-ink-muted">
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
