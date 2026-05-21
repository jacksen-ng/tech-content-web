'use client'

interface PlaceholderSkeletonProps {
  isStreaming: boolean
}

export function PlaceholderSkeleton({ isStreaming }: PlaceholderSkeletonProps) {
  return (
    <div className="max-w-2xl mx-auto flex flex-col items-center justify-center h-full text-center space-y-8">
      <div className="w-full space-y-4 opacity-10">
        <div className="h-4 w-3/4 bg-black rounded" />
        <div className="h-4 w-1/2 bg-black rounded" />
        <div className="space-y-2 pt-4">
          <div className="h-3 w-full bg-black rounded" />
          <div className="h-3 w-full bg-black rounded" />
          <div className="h-3 w-5/6 bg-black rounded" />
        </div>
      </div>
      <p className="text-sm font-medium text-ink-muted">
        {isStreaming ? 'ライターが考え中…' : '書きたいことを教えてください。'}
      </p>
    </div>
  )
}
