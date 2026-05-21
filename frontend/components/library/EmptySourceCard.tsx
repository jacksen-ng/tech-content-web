'use client'

export function EmptySourceCard() {
  return (
    <div className="rounded-md border border-ink-border p-6 space-y-4">
      <div className="space-y-3 opacity-10">
        <div className="h-3 w-3/4 bg-black rounded" />
        <div className="h-3 w-1/2 bg-black rounded" />
        <div className="space-y-2 pt-2">
          <div className="h-2 w-full bg-black rounded" />
          <div className="h-2 w-full bg-black rounded" />
          <div className="h-2 w-5/6 bg-black rounded" />
        </div>
      </div>
      <p className="text-xs text-ink-muted">コンテンツは準備中です。</p>
    </div>
  )
}
