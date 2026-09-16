'use client'

import { useState } from 'react'
import type { UserProfile } from '@/lib/types'

type Draft = { content: string; saved_at?: string }

function draftsFrom(raw: string | null): Draft[] {
  if (!raw) return []
  const data: unknown = JSON.parse(raw)
  if (!Array.isArray(data)) throw new Error('Invalid drafts')
  return data.filter((entry): entry is Draft => !!entry && typeof entry === 'object' && typeof entry.content === 'string')
}

function download(name: string, content: string) {
  const url = URL.createObjectURL(new Blob([content], { type: 'application/json' }))
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = name
  anchor.click()
  window.setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function LocalDrafts({ ownerId, disabled, onLoad, onProfile }: {
  ownerId: string
  disabled: boolean
  onLoad: (text: string) => void
  onProfile: (profile: UserProfile) => void
}) {
  const [open, setOpen] = useState(false)
  const [drafts, setDrafts] = useState<Draft[]>([])
  const [legacy, setLegacy] = useState(false)
  const [message, setMessage] = useState<string | null>(null)
  const key = `tech_content_drafts_v2:${ownerId}`

  const show = () => {
    if (disabled) return
    try {
      setDrafts(draftsFrom(localStorage.getItem(key)))
      setLegacy(!!(localStorage.getItem('tech_content_drafts_v1') || localStorage.getItem('user_profile_v1')))
      setOpen(!open)
    } catch {
      setMessage('保存された内容を読み込めませんでした。')
    }
  }

  const importLegacy = () => {
    if (disabled) return
    try {
      const oldDrafts = draftsFrom(localStorage.getItem('tech_content_drafts_v1'))
      const existing = draftsFrom(localStorage.getItem(key))
      const combined = [...existing]
      for (const draft of oldDrafts) {
        if (!combined.some((entry) => entry.content === draft.content && entry.saved_at === draft.saved_at)) combined.push(draft)
      }
      localStorage.setItem(key, JSON.stringify(combined))
      setDrafts(combined)
      const rawProfile = localStorage.getItem('user_profile_v1')
      if (!localStorage.getItem(`user_profile_v2:${ownerId}`) && rawProfile) {
        const profile = JSON.parse(rawProfile)
        if (profile && ['beginner', 'intermediate', 'advanced'].includes(profile.level)) {
          onProfile({
            level: profile.level,
            role: ['student', 'junior', 'mid', 'senior', 'other'].includes(profile.role) ? profile.role : null,
            ai_coding_tools: Array.isArray(profile.ai_coding_tools) ? profile.ai_coding_tools.filter((item: unknown) => typeof item === 'string') : [],
            interest_topics: Array.isArray(profile.interest_topics) ? profile.interest_topics.filter((item: unknown) => typeof item === 'string') : [],
          })
        }
      }
      setMessage('以前の内容をこのアカウントにコピーしました。元のデータは残っています。')
    } catch {
      setMessage('一部の内容をコピーできませんでした。元のデータをファイルに保存してください。')
    }
  }

  return (
    <div className="absolute bottom-6 left-6 z-10 max-w-sm text-sm">
      <button className="rounded border border-ink-border bg-white px-3 py-2" aria-expanded={open} onClick={show} disabled={disabled}>保存した下書き</button>
      {open && (
        <div className="mt-2 max-h-64 overflow-auto rounded border border-ink-border bg-white p-4 shadow-sm">
          <p className="mb-2">このアカウントの下書き</p>
          {drafts.length === 0 && <p className="text-ink-muted">下書きはまだありません。</p>}
          {drafts.map((draft, index) => (
            <button key={index} className="block w-full truncate py-2 text-left underline" disabled={disabled} onClick={() => { if (!disabled) onLoad(draft.content) }}>
              {draft.content.split('\n').find((line) => line.trim())?.slice(0, 60) || '下書き'}
            </button>
          ))}
          {legacy && (
            <div className="mt-3 border-t border-ink-border pt-3">
              <p>このブラウザーに以前の下書きや設定があります。</p>
              <button className="mt-2 block underline" disabled={disabled} onClick={importLegacy}>このアカウントにコピー</button>
              <button className="mt-2 block underline" onClick={() => {
                try {
                  download('tech-content-legacy.json', JSON.stringify({ drafts: localStorage.getItem('tech_content_drafts_v1'), profile: localStorage.getItem('user_profile_v1') }, null, 2))
                } catch { setMessage('ファイルに保存できませんでした。') }
              }}>以前のデータをファイルに保存</button>
            </div>
          )}
        </div>
      )}
      {message && <p role="status" className="mt-2 bg-white p-2">{message}</p>}
    </div>
  )
}
