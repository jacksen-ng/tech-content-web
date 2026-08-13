'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'
import { OnboardingModal } from '@/components/onboarding/OnboardingModal'
import { OutputColumn } from '@/components/output/OutputColumn'
import { OverwriteConfirm } from '@/components/output/OverwriteConfirm'
import { WorkflowPanel } from '@/components/workflow/WorkflowPanel'
import { useChatStream } from '@/hooks/useChatStream'
import { useSupabaseSession } from '@/hooks/useSupabaseSession'
import { useUserProfile } from '@/hooks/useUserProfile'
import type {
  ArticleBrief,
  BriefSuggestions,
  LlmProvider,
  ProposePayload,
  UserProfile,
  WorkflowKind,
} from '@/lib/types'

type PendingPropose = { messageId: string; payload: ProposePayload } | null
type BriefInputMode = 'idea' | 'fragments'
const DRAFT_STORAGE_KEY = 'tech_content_drafts_v1'
const LOADING_BRIEF = 'AI がブリーフ候補を作成中…'
const LOADING_OUTLINE = 'AI が構成案を作成中…'
const LOADING_ANALYZE = 'AI が内容を分析中…'
const LOADING_DRAFT = '記事を生成中…'
const LOADING_REGENERATE = '指示を反映して再生成中…'

export default function WorkspacePage() {
  const router = useRouter()
  const { session, isLoaded: isSessionLoaded } = useSupabaseSession()
  const { profile, setProfile, isLoaded } = useUserProfile()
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
  } = useChatStream()

  const isSignedOut = isSessionLoaded && !session

  useEffect(() => {
    if (isSignedOut) router.replace('/login?redirect=/workspace')
  }, [isSignedOut, router])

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
    const nextBrief = payload.article_brief ?? articleBrief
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
    if (!editorContent.trim()) return
    const stored = window.localStorage.getItem(DRAFT_STORAGE_KEY)
    const drafts = stored ? JSON.parse(stored) as unknown[] : []
    const next = [
      {
        saved_at: new Date().toISOString(),
        workflow,
        article_brief: articleBrief,
        content: editorContent,
      },
      ...drafts,
    ].slice(0, 20)
    window.localStorage.setItem(DRAFT_STORAGE_KEY, JSON.stringify(next))
    setSaveStatus('このブラウザに保存しました')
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

  if (!isSessionLoaded || !session) {
    return (
      <main className="flex min-h-full items-center justify-center">
        <p className="text-sm text-ink-muted">読み込み中…</p>
      </main>
    )
  }

  return (
    <main className="workspace-frame app-panel">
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
  return next
}
