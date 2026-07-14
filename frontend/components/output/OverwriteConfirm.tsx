'use client'

interface OverwriteConfirmProps {
  open: boolean
  onCancel: () => void
  onConfirm: () => void
}

export function OverwriteConfirm({ open, onCancel, onConfirm }: OverwriteConfirmProps) {
  if (!open) return null
  return (
    <div className="modal-backdrop fixed inset-0 z-50 flex items-center justify-center bg-black/30 px-4">
      <div className="modal-panel w-full max-w-md rounded-lg border border-ink-border bg-white p-6 shadow-lg">
        <h2 className="text-base font-medium tracking-tight">上書きしますか？</h2>
        <p className="mt-2 text-xs text-ink-muted">
          現在右側に記入中の内容を破棄して、新しい記事に置き換えます。
        </p>
        <div className="mt-6 flex items-center justify-end gap-3">
          <button
            type="button"
            onClick={onCancel}
            className="pressable rounded-md border border-ink-border bg-white px-4 py-2 text-xs text-ink-text hover:bg-zinc-50"
          >
            キャンセル
          </button>
          <button
            type="button"
            onClick={onConfirm}
            className="pressable rounded-md bg-black px-4 py-2 text-xs font-medium text-white hover:bg-zinc-800"
          >
            上書きする
          </button>
        </div>
      </div>
    </div>
  )
}
