'use client'

interface OverwriteConfirmProps {
  open: boolean
  onCancel: () => void
  onConfirm: () => void
}

export function OverwriteConfirm({ open, onCancel, onConfirm }: OverwriteConfirmProps) {
  if (!open) return null
  return (
    <div className="modal-backdrop fixed inset-0 z-50 flex items-center justify-center bg-black/25 px-4 backdrop-blur-sm">
      <div className="modal-panel w-full max-w-md rounded-[22px] border border-white/80 bg-[#fcfcfa] p-7 shadow-[0_30px_90px_rgba(23,23,23,0.2)]">
        <div className="app-page-eyebrow">REPLACE DRAFT</div>
        <h2 className="mt-3 text-xl font-semibold tracking-[-0.035em]">上書きしますか？</h2>
        <p className="mt-2 text-xs leading-relaxed text-ink-muted">
          現在右側に記入中の内容を破棄して、新しい記事に置き換えます。
        </p>
        <div className="mt-6 flex items-center justify-end gap-3">
          <button
            type="button"
            onClick={onCancel}
            className="pressable rounded-full border border-app-line bg-white px-4 py-2.5 text-xs text-ink-text shadow-sm hover:bg-zinc-50"
          >
            キャンセル
          </button>
          <button
            type="button"
            onClick={onConfirm}
            className="pressable rounded-full bg-black px-5 py-2.5 text-xs font-medium text-white shadow-sm hover:bg-zinc-800"
          >
            上書きする
          </button>
        </div>
      </div>
    </div>
  )
}
