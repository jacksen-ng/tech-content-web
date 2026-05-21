'use client'

import { useCallback, useRef, useState } from 'react'
import { chat } from '@/lib/api'
import { parseSseStream } from '@/lib/sse'
import type {
  ChatMessage,
  ChatMode,
  ChatRequest,
  ChatSource,
  LlmProvider,
  ProposePayload,
  UserProfile,
} from '@/lib/types'

export function useChatStream() {
  const [conversation, setConversation] = useState<ChatMessage[]>([])
  const [draftOutput, setDraftOutput] = useState('')
  const [draftSession, setDraftSession] = useState(0)
  const [sources, setSources] = useState<ChatSource[]>([])
  const [activeMode, setActiveMode] = useState<ChatMode>('chat')
  const [isStreaming, setIsStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const lastPublisherRef = useRef<ChatRequest['publisher']>(null)
  const lastProviderRef = useRef<LlmProvider | undefined>(undefined)

  const tokenQueue = useRef<string[]>([])
  const flushTimer = useRef<ReturnType<typeof setInterval> | null>(null)
  const doneRef = useRef(false)
  const sessionIdRef = useRef<string | null>(null)
  const activeModeRef = useRef<ChatMode>('chat')
  const assistantMessageIdRef = useRef<string | null>(null)

  const removeEmptyAssistantPlaceholder = useCallback(() => {
    const assistantId = assistantMessageIdRef.current
    if (!assistantId) return
    setConversation((prev) => {
      const msg = prev.find((item) => item.id === assistantId)
      if (!msg || msg.content.trim()) return prev
      return prev.filter((item) => item.id !== assistantId)
    })
  }, [])

  const appendAssistantTokens = useCallback((text: string) => {
    const assistantId = assistantMessageIdRef.current
    if (!assistantId) return
    setConversation((prev) =>
      prev.map((item) =>
        item.id === assistantId
          ? {
              ...item,
              content: item.content + text,
            }
          : item,
      ),
    )
  }, [])

  const stopFlushing = useCallback(() => {
    if (flushTimer.current) {
      clearInterval(flushTimer.current)
      flushTimer.current = null
    }
    tokenQueue.current = []
    doneRef.current = false
  }, [])

  const startFlushing = useCallback(() => {
    if (flushTimer.current) return
    flushTimer.current = setInterval(() => {
      const queue = tokenQueue.current
      if (queue.length === 0) {
        if (doneRef.current) {
          if (activeModeRef.current === 'chat') {
            removeEmptyAssistantPlaceholder()
          }
          stopFlushing()
          setIsStreaming(false)
        }
        return
      }
      const count = Math.max(1, Math.floor(queue.length / 10))
      const batch = queue.splice(0, count).join('')
      if (activeModeRef.current === 'draft') {
        setDraftOutput((prev) => prev + batch)
      } else {
        appendAssistantTokens(batch)
      }
    }, 20)
  }, [appendAssistantTokens, removeEmptyAssistantPlaceholder, stopFlushing])

  const newMessageId = useCallback(
    () => `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    [],
  )

  const send = useCallback(
    async (req: ChatRequest) => {
      if (isStreaming) return

      const mode = req.mode ?? 'chat'
      activeModeRef.current = mode
      setActiveMode(mode)
      assistantMessageIdRef.current = null

      const userMessageId = newMessageId()
      setConversation((prev) => [
        ...prev,
        {
          id: userMessageId,
          role: 'user',
          content: req.message,
        },
      ])

      if (req.publisher !== undefined) {
        lastPublisherRef.current = req.publisher ?? null
      }
      if (req.provider !== undefined) {
        lastProviderRef.current = req.provider
      }

      if (mode === 'chat') {
        const assistantId = newMessageId()
        assistantMessageIdRef.current = assistantId
        setConversation((prev) => [
          ...prev,
          {
            id: assistantId,
            role: 'assistant',
            content: '',
          },
        ])
      } else {
        setDraftOutput('')
        setSources([])
        setDraftSession((n) => n + 1)
      }

      setError(null)
      tokenQueue.current = []
      doneRef.current = false
      setIsStreaming(true)

      try {
        const response = await chat({
          ...req,
          mode,
          session_id: req.session_id ?? sessionIdRef.current,
        })
        if (!response.body) throw new Error('ReadableStream not supported')
        startFlushing()

        for await (const event of parseSseStream(response.body)) {
          switch (event.type) {
            case 'session':
              sessionIdRef.current = event.session_id
              break
            case 'token':
              for (const ch of event.text) tokenQueue.current.push(ch)
              break
            case 'source': {
              const next: ChatSource = {
                title: event.title,
                url: event.url,
                publisher: event.publisher,
                availability: event.availability,
                published_at: event.published_at,
              }
              if (activeModeRef.current === 'draft') {
                setSources((prev) => [...prev, next])
              } else {
                const assistantId = assistantMessageIdRef.current
                if (assistantId) {
                  setConversation((prev) =>
                    prev.map((item) =>
                      item.id === assistantId
                        ? { ...item, sources: [...(item.sources ?? []), next] }
                        : item,
                    ),
                  )
                }
              }
              break
            }
            case 'propose': {
              const assistantId = assistantMessageIdRef.current
              if (assistantId) {
                const payload: ProposePayload = {
                  topic: event.topic,
                  outline: event.outline,
                  target_audience: event.target_audience,
                  angle: event.angle,
                }
                setConversation((prev) =>
                  prev.map((item) =>
                    item.id === assistantId
                      ? { ...item, propose: payload, proposeStatus: 'pending' }
                      : item,
                  ),
                )
              }
              break
            }
            case 'provider_switch': {
              const assistantId = assistantMessageIdRef.current
              if (assistantId) {
                setConversation((prev) =>
                  prev.map((item) =>
                    item.id === assistantId
                      ? { ...item, providerSwitchedTo: event.provider }
                      : item,
                  ),
                )
              }
              break
            }
            case 'error':
              setError(event.message)
              break
            case 'done':
              doneRef.current = true
              break
            case 'tool_call':
              break
          }
        }
      } catch (e) {
        stopFlushing()
        if (activeModeRef.current === 'chat') {
          removeEmptyAssistantPlaceholder()
        }
        setError(e instanceof Error ? e.message : 'エラーが発生しました')
        setIsStreaming(false)
      }
    },
    [
      isStreaming,
      newMessageId,
      removeEmptyAssistantPlaceholder,
      startFlushing,
      stopFlushing,
    ],
  )

  const setProposeStatus = useCallback(
    (messageId: string, status: ChatMessage['proposeStatus']) => {
      setConversation((prev) =>
        prev.map((item) =>
          item.id === messageId ? { ...item, proposeStatus: status } : item,
        ),
      )
    },
    [],
  )

  const confirmPropose = useCallback(
    async (messageId: string, payload: ProposePayload, userProfile: UserProfile | null = null) => {
      setProposeStatus(messageId, 'accepted')
      const message = _composeDraftMessage(payload)
      await send({
        message,
        mode: 'draft',
        publisher: lastPublisherRef.current,
        topic: payload.topic,
        user_profile: userProfile,
        provider: lastProviderRef.current,
      })
    },
    [send, setProposeStatus],
  )

  const declinePropose = useCallback(
    (messageId: string) => {
      setProposeStatus(messageId, 'declined')
    },
    [setProposeStatus],
  )

  return {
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
  }
}


function _composeDraftMessage(p: ProposePayload): string {
  const parts: string[] = [`「${p.topic}」で完成記事を生成してください。`]
  if (p.target_audience) parts.push(`対象読者: ${p.target_audience}`)
  if (p.angle) parts.push(`切り口: ${p.angle}`)
  if (p.outline) parts.push(`構成案:\n${p.outline}`)
  return parts.join('\n')
}
