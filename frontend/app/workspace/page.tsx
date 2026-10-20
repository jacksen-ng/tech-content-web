'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { OnboardingModal } from '@/components/onboarding/OnboardingModal'
import { OutputColumn } from '@/components/output/OutputColumn'
import { OverwriteConfirm } from '@/components/output/OverwriteConfirm'
import { WorkflowPanel } from '@/components/workflow/WorkflowPanel'
import { useChatStream } from '@/hooks/useChatStream'
import { useAuthSession } from '@/hooks/useAuthSession'
import { refreshAuth } from '@/lib/auth-session'
import { LocalDrafts } from '@/components/auth/LocalDrafts'
import { useUserProfile } from '@/hooks/useUserProfile'
import type {
  ArticleBrief,
  BriefSuggestions,
  LlmProvider,
  ProposePayload,
  UserProfile,
  WorkflowKind,
} from '@/lib/types'
import { PRACTICE_KEYS } from '@/lib/types'

type PendingPropose = { messageId: string; payload: ProposePayload } | null
type BriefInputMode = 'idea' | 'fragments'
const LOADING_BRIEF = 'AI がブリーフ候補を作成中…'
const LOADING_OUTLINE = 'AI が構成案を作成中…'
const LOADING_ANALYZE = 'AI が内容を分析中…'
const LOADING_DRAFT = '記事を生成中…'
const LOADING_REGENERATE = '指示を反映して再生成中…'

export default function WorkspacePage() {
  const router = useRouter()
  const { session, status } = useAuthSession()
  const [ownerId, setOwnerId] = useState<string | null>(null)

  useEffect(() => {
    if (!ownerId && status === 'signed-in' && session) {
      const timer = window.setTimeout(() => setOwnerId(session.user.id), 0)
      return () => window.clearTimeout(timer)
    }
  }, [ownerId, session, status])

  useEffect(() => {
    if (!ownerId && status === 'signed-out') router.replace('/login?redirect=/workspace')
  }, [ownerId, status, router])

  if (!ownerId) {
    return (
      <main className="flex min-h-full flex-col items-center justify-center gap-4">
        <p className="text-sm text-ink-muted">{status === 'unavailable' ? '一時的にログインを確認できません。' : '読み込み中…'}</p>
        {status === 'unavailable' && <button onClick={() => void refreshAuth()} className="text-sm text-accent underline">もう一度確認する</button>}
      </main>
    )
  }
  return <WorkspaceEditor ownerId={ownerId} authenticated={status === 'signed-in' && session?.user.id === ownerId} unavailable={status === 'unavailable'} />
}

function WorkspaceEditor({ ownerId, authenticated, unavailable }: { ownerId: string; authenticated: boolean; unavailable: boolean }) {
  const { profile, setProfile, isLoaded } = useUserProfile(ownerId)
  const {
    conversation,
    draftOutput,
    draftSession,
    sources,
    phases,
    draftWorkflow,
    briefSuggestions,
    actionLabel,
    activeMode,
    isStreaming,
    error,
    send,
    confirmPropose,
    declinePropose,
  } = useChatStream(ownerId, authenticated)

  const [modalOpen, setModalOpen] = useState(false)
  const [editorContent, setEditorContent] = useState('')
  const [rightDirtyByUser, setRightDirtyByUser] = useState(false)
  const [pendingPropose, setPendingPropose] = useState<PendingPropose>(null)
  const [provider, setProvider] = useState<LlmProvider>('openai')
  const [workflow, setWorkflow] = useState<WorkflowKind | null>(null)
  const [briefInputMode, setBriefInputMode] = useState<BriefInputMode>('idea')
  const [articleBrief, setArticleBrief] = useState<ArticleBrief>({})
  const [topicNotes, setTopicNotes] = useState('')
  const [existingContent, setExistingContent] = useState('')
  const [saveStatus, setSaveStatus] = useState<string | null>(null)
  const lastSeenDraftSessionRef = useRef(0)

  useEffect(() => {
    if (isLoaded && !profile) {
      setModalOpen(true)
    }
  }, [isLoaded, profile])

  useEffect(() => {
    const handler = () => setModalOpen(true)
    window.addEventListener('open-onboarding', handler)
    return () => window.removeEventListener('open-onboarding', handler)
  }, [])

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    if (params.get('settings') !== '1') return
    const timeout = window.setTimeout(() => setModalOpen(true), 0)
    return () => window.clearTimeout(timeout)
  }, [])

  useEffect(() => {
    if (draftSession === 0) return
    if (draftSession !== lastSeenDraftSessionRef.current) {
      lastSeenDraftSessionRef.current = draftSession
      setEditorContent('')
      setRightDirtyByUser(false)
    }
    setEditorContent(draftOutput)
  }, [draftOutput, draftSession])

  const handleEditorChange = useCallback(
    (next: string) => {
      setEditorContent(next)
      if (!isStreaming) {
        setRightDirtyByUser(true)
      }
    },
    [isStreaming],
  )

  const updateBrief = useCallback((next: ArticleBrief) => {
    setArticleBrief(next)
  }, [])

  const handleSelectWorkflow = (next: WorkflowKind) => {
    setWorkflow(next)
    setSaveStatus(null)
  }

  const handleGenerateOutline = async () => {
    const nextBrief = {
      ...withSuggestedDefaults(articleBrief, briefSuggestions),
      topic: articleBrief.topic || briefSuggestions?.article_brief?.topic || firstLine(topicNotes),
      outline: null,
    }
    setArticleBrief(nextBrief)
    await send({
      message: topicNotes || nextBrief.topic || '記事の構成案を作ってください。',
      mode: 'chat',
      workflow: 'generate_new',
      stage: 'outline',
      topic: nextBrief.topic,
      article_brief: nextBrief,
      user_profile: profile,
      provider,
    }, {
      showUserMessage: false,
      actionLabel: LOADING_OUTLINE,
      assistantPresentation: 'workflow',
    })
  }

  const handleSuggestBrief = async () => {
    const nextBrief = withSuggestedDefaults(articleBrief, briefSuggestions)
    await send({
      message: [
        'ブリーフ候補を作ってください。',
        topicNotes || articleBrief.topic || 'ブリーフ候補を作ってください。',
      ].join('\n'),
      mode: 'chat',
      workflow: 'generate_new',
      stage: 'brief_suggest',
      topic: articleBrief.topic || null,
      article_brief: nextBrief,
      user_profile: profile,
      provider,
    }, {
      showUserMessage: false,
      actionLabel: LOADING_BRIEF,
      assistantPresentation: 'workflow',
    })
  }

  const handleAnalyzeExisting = async () => {
    await send({
      message: '貼り付けた内容を分析して、改善方針を提案してください。',
      mode: 'chat',
      workflow: 'improve_existing',
      stage: 'analyze',
      existing_content: existingContent,
      article_brief: articleBrief,
      user_profile: profile,
      provider,
    }, {
      showUserMessage: false,
      actionLabel: LOADING_ANALYZE,
      assistantPresentation: 'workflow',
    })
  }

  const handleAcceptPropose = async (messageId: string, payload: ProposePayload) => {
    if (rightDirtyByUser && editorContent.trim().length > 0) {
      setPendingPropose({ messageId, payload })
      return
    }
    await runPropose(messageId, payload)
  }

  const handleDeclinePropose = (messageId: string) => {
    declinePropose(messageId)
  }

  const handleConfirmOverwrite = async () => {
    if (!pendingPropose) return
    setEditorContent('')
    setRightDirtyByUser(false)
    await runPropose(pendingPropose.messageId, pendingPropose.payload)
    setPendingPropose(null)
  }

  const handleCancelOverwrite = () => {
    setPendingPropose(null)
  }

  const handleSaveProfile = (next: UserProfile) => {
    setProfile(next)
    setModalOpen(false)
  }

  const runPropose = async (messageId: string, payload: ProposePayload) => {
    const nextBrief = payload.article_brief
      ? { ...payload.article_brief, ...practiceFields(articleBrief) }
      : articleBrief
    setArticleBrief(nextBrief)
    await confirmPropose(messageId, payload, profile, {
      workflow: payload.workflow ?? workflow ?? 'generate_new',
      stage: payload.stage ?? (payload.workflow === 'improve_existing' ? 'rewrite' : 'draft'),
      existingContent: payload.workflow === 'improve_existing' || workflow === 'improve_existing'
        ? existingContent
        : null,
      articleBrief: nextBrief,
      actionLabel: LOADING_DRAFT,
    })
  }

  const handleCopy = async () => {
    if (!editorContent.trim()) return
    await navigator.clipboard.writeText(editorContent)
    setSaveStatus('コピーしました')
  }

  const handleSaveDraft = () => {
    if (!editorContent.trim()) return true
    try {
      const key = `tech_content_drafts_v2:${ownerId}`
      const stored = window.localStorage.getItem(key)
      const parsed = stored ? JSON.parse(stored) : []
      const drafts = Array.isArray(parsed) ? parsed : []
      const next = [
        {
          saved_at: new Date().toISOString(),
          workflow,
          article_brief: articleBrief,
          content: editorContent,
        },
        ...drafts,
      ].slice(0, 20)
      window.localStorage.setItem(key, JSON.stringify(next))
      setSaveStatus('このアカウントの下書きをブラウザーに保存しました')
      return true
    } catch {
      setSaveStatus('保存できませんでした。内容をコピーしてください。')
      return false
    }
  }

  const handleRegenerate = async (feedback: string) => {
    const activeWorkflow = workflow ?? 'generate_new'
    await send({
      message: `次の指示で再生成してください。\n${feedback}`,
      mode: 'draft',
      workflow: activeWorkflow,
      stage: activeWorkflow === 'improve_existing' ? 'rewrite' : 'draft',
      existing_content: activeWorkflow === 'improve_existing' ? existingContent : null,
      article_brief: articleBrief,
      revision_feedback: feedback,
      topic: articleBrief.topic,
      user_profile: profile,
      provider,
    }, {
      showUserMessage: false,
      actionLabel: LOADING_REGENERATE,
    })
  }

  return (
    <main className="workspace-frame app-panel">
      {!authenticated && (
        <div role="status" className="absolute left-6 top-4 z-20 max-w-lg border border-ink-border bg-white p-4 text-sm text-ink-text shadow-sm">
          <p>{unavailable ? '一時的にログインを確認できません。編集中の内容を保存して、しばらくしてからお試しください。' : 'ログイン状態が変更されました。編集中の内容を保存してから、ログインしてください。'}</p>
          <div className="mt-2 flex gap-4">
            <Link href="/login" target="_blank" rel="noopener noreferrer" className="underline">別のタブでログイン</Link>
            <button className="underline" onClick={() => void refreshAuth()}>もう一度確認する</button>
            <button className="underline" onClick={() => { if (handleSaveDraft()) window.location.reload() }}>保存してから再読み込み</button>
          </div>
        </div>
      )}
      <LocalDrafts
        ownerId={ownerId}
        disabled={isStreaming || !authenticated}
        onProfile={setProfile}
        onLoad={(text) => {
          if (editorContent.trim() && !window.confirm('編集中の内容を下書きに置き換えますか？必要な内容は先に保存してください。')) return
          setEditorContent(text)
          setRightDirtyByUser(true)
        }}
      />
      <WorkflowPanel
        workflow={workflow}
        articleBrief={articleBrief}
        briefSuggestions={briefSuggestions}
        briefInputMode={briefInputMode}
        topicNotes={topicNotes}
        existingContent={existingContent}
        conversation={conversation}
        actionLabel={actionLabel}
        isStreaming={isStreaming}
        provider={provider}
        onSelectWorkflow={handleSelectWorkflow}
        onProviderChange={setProvider}
        onBriefInputModeChange={setBriefInputMode}
        onBriefChange={updateBrief}
        onTopicNotesChange={setTopicNotes}
        onExistingContentChange={setExistingContent}
        onSuggestBrief={handleSuggestBrief}
        onGenerateOutline={handleGenerateOutline}
        onAnalyzeExisting={handleAnalyzeExisting}
        onAcceptPropose={handleAcceptPropose}
        onDeclinePropose={handleDeclinePropose}
      />
      <OutputColumn
        value={editorContent}
        onChange={handleEditorChange}
        isStreaming={isStreaming && activeMode === 'draft'}
        actionLabel={actionLabel}
        sources={sources}
        phases={phases}
        workflow={draftWorkflow}
        onCopy={handleCopy}
        onSave={handleSaveDraft}
        onRegenerate={handleRegenerate}
        saveStatus={saveStatus}
        compareOriginal={workflow === 'improve_existing' ? existingContent : null}
      />
      <OnboardingModal
        open={modalOpen}
        initial={profile}
        onSubmit={handleSaveProfile}
        onDismiss={() => setModalOpen(false)}
      />
      <OverwriteConfirm
        open={!!pendingPropose}
        onCancel={handleCancelOverwrite}
        onConfirm={handleConfirmOverwrite}
      />
      {error && (
        <div className="absolute bottom-6 right-6 max-w-sm rounded-md border border-ink-border bg-white px-4 py-3 text-sm text-ink-text shadow-sm">
          {error}
        </div>
      )}
    </main>
  )
}

function firstLine(value: string): string {
  return value
    .split('\n')
    .map((line) => line.trim())
    .find(Boolean) ?? ''
}

function withSuggestedDefaults(
  current: ArticleBrief,
  suggestions: BriefSuggestions | null,
): ArticleBrief {
  const suggested = suggestions?.article_brief ?? {}
  const next: ArticleBrief = { ...suggested }
  for (const [key, value] of Object.entries(current) as [keyof ArticleBrief, ArticleBrief[keyof ArticleBrief]][]) {
    if (Array.isArray(value)) {
      if (value.length > 0) next[key] = value as never
      continue
    }
    if (typeof value === 'string' && value.trim()) {
      next[key] = value as never
    }
  }
  return { ...next, ...practiceFields(current) }
}

function practiceFields(brief: ArticleBrief): Pick<ArticleBrief, typeof PRACTICE_KEYS[number]> {
  return Object.fromEntries(PRACTICE_KEYS.map((key) => [key, brief[key] ?? null]))
}
