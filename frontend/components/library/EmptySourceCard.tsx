'use client'

export function EmptySourceCard() {
  return (
    <div className="space-y-5 rounded-2xl border border-app-line bg-white/70 p-5 shadow-sm">
      <div className="space-y-3 opacity-[0.07]">
        <div className="h-2.5 w-3/4 rounded-full bg-black" />
        <div className="h-2.5 w-1/2 rounded-full bg-black" />
        <div className="space-y-2 pt-2">
          <div className="h-2 w-full rounded-full bg-black" />
          <div className="h-2 w-full rounded-full bg-black" />
          <div className="h-2 w-5/6 rounded-full bg-black" />
        </div>
      </div>
      <p className="text-[10px] text-ink-muted">コンテンツを読み込んでいます。</p>
    </div>
  )
}
