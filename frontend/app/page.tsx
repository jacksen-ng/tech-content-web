'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { IntentColumn } from '@/components/intent/IntentColumn'
import { OnboardingModal } from '@/components/onboarding/OnboardingModal'
import { OutputColumn } from '@/components/output/OutputColumn'
import { OverwriteConfirm } from '@/components/output/OverwriteConfirm'
import { useChatStream } from '@/hooks/useChatStream'
import { useStageMachine } from '@/hooks/useStageMachine'
import { useUserProfile } from '@/hooks/useUserProfile'
import type { LlmProvider, ProposePayload, UserProfile } from '@/lib/types'

type PendingPropose = { messageId: string; payload: ProposePayload } | null

export default function Page() {
  const { stage, advance } = useStageMachine()
  const { profile, setProfile, isLoaded } = useUserProfile()
  const {
    conversation,
    draftOutput,
    draftSession,
    sources,
    activeMode,
    isStreaming,
    error,
    send,
    confirmPropose,
    declinePropose,
  } = useChatStream()

  const [modalOpen, setModalOpen] = useState(false)
  const [editorContent, setEditorContent] = useState('')
  const [rightDirtyByUser, setRightDirtyByUser] = useState(false)
  const [pendingPropose, setPendingPropose] = useState<PendingPropose>(null)
  const [provider, setProvider] = useState<LlmProvider>('openai')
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

  const handleSubmit = async (prompt: string) => {
    await send({ message: prompt, mode: 'chat', user_profile: profile, provider })
    advance()
  }

  const handleAcceptPropose = (messageId: string, payload: ProposePayload) => {
    if (rightDirtyByUser && editorContent.trim().length > 0) {
      setPendingPropose({ messageId, payload })
      return
    }
    confirmPropose(messageId, payload, profile)
  }

  const handleDeclinePropose = (messageId: string) => {
    declinePropose(messageId)
  }

  const handleConfirmOverwrite = () => {
    if (!pendingPropose) return
    setEditorContent('')
    setRightDirtyByUser(false)
    confirmPropose(pendingPropose.messageId, pendingPropose.payload, profile)
    setPendingPropose(null)
  }

  const handleCancelOverwrite = () => {
    setPendingPropose(null)
  }

  const handleSaveProfile = (next: UserProfile) => {
    setProfile(next)
    setModalOpen(false)
  }

  return (
    <>
      <IntentColumn
        stage={stage}
        conversation={conversation}
        isStreaming={isStreaming}
        provider={provider}
        onProviderChange={setProvider}
        onSubmit={handleSubmit}
        onAcceptPropose={handleAcceptPropose}
        onDeclinePropose={handleDeclinePropose}
      />
      <OutputColumn
        value={editorContent}
        onChange={handleEditorChange}
        isStreaming={isStreaming && activeMode === 'draft'}
        sources={sources}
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
    </>
  )
}
