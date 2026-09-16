'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { chat } from '@/lib/api'
import { parseSseStream } from '@/lib/sse'
import type {
  ArticleBrief,
  BriefSuggestions,
  ChatMessage,
  ChatMode,
  ChatRequest,
  ChatSource,
  GenerationPhase,
  LlmProvider,
  ProposePayload,
  UserProfile,
  WorkflowKind,
  WorkflowStage,
} from '@/lib/types'

type ConfirmOptions = {
  workflow?: WorkflowKind | null
  stage?: WorkflowStage | null
  existingContent?: string | null
  articleBrief?: ArticleBrief | null
  revisionFeedback?: string | null
  actionLabel?: string | null
}

type SendOptions = {
  showUserMessage?: boolean
  actionLabel?: string | null
  assistantPresentation?: ChatMessage['presentation']
}

export function useChatStream(ownerId: string, authenticated: boolean) {
  const [conversation, setConversation] = useState<ChatMessage[]>([])
  const [draftOutput, setDraftOutput] = useState('')
  const [draftSession, setDraftSession] = useState(0)
  const [sources, setSources] = useState<ChatSource[]>([])
  const [phases, setPhases] = useState<GenerationPhase[]>([])
  const [draftWorkflow, setDraftWorkflow] = useState<WorkflowKind | null>(null)
  const [briefSuggestions, setBriefSuggestions] = useState<BriefSuggestions | null>(null)
  const [actionLabel, setActionLabel] = useState<string | null>(null)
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
  const controllerRef = useRef<AbortController | null>(null)
  const requestEpoch = useRef(0)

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

  useEffect(() => {
    if (!authenticated) {
      requestEpoch.current += 1
      controllerRef.current?.abort()
      stopFlushing()
      sessionIdRef.current = null
      const timer = window.setTimeout(() => {
        setIsStreaming(false)
        setActionLabel(null)
      }, 0)
      return () => window.clearTimeout(timer)
    }
  }, [authenticated, ownerId, stopFlushing])

  useEffect(() => () => {
    requestEpoch.current += 1
    controllerRef.current?.abort()
    stopFlushing()
  }, [stopFlushing])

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
          setActionLabel(null)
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
    async (req: ChatRequest, options: SendOptions = {}) => {
      if (isStreaming) return
      if (!authenticated) {
        setError('編集中の内容を保存してから、再度ログインしてください。')
        return
      }
      controllerRef.current?.abort()
      const controller = new AbortController()
      controllerRef.current = controller
      const epoch = ++requestEpoch.current

      const mode = req.mode ?? 'chat'
      const showUserMessage = options.showUserMessage ?? true
      const assistantPresentation = options.assistantPresentation ?? 'chat'
      activeModeRef.current = mode
      setActiveMode(mode)
      assistantMessageIdRef.current = null

      if (showUserMessage) {
        const userMessageId = newMessageId()
        setConversation((prev) => [
          ...prev,
          {
            id: userMessageId,
            role: 'user',
            content: req.message,
          },
        ])
      }

      if (req.publisher !== undefined) {
        lastPublisherRef.current = req.publisher ?? null
      }
      if (req.provider !== undefined) {
        lastProviderRef.current = req.provider
      }

      if (mode === 'chat') {
        if (req.stage === 'brief_suggest') {
          setBriefSuggestions(null)
        }
        const assistantId = newMessageId()
        assistantMessageIdRef.current = assistantId
        setConversation((prev) => [
          ...prev,
          {
            id: assistantId,
            role: 'assistant',
            content: '',
            presentation: assistantPresentation,
            workflowStage: req.stage ?? null,
          },
        ])
      }

      setError(null)
      tokenQueue.current = []
      doneRef.current = false
      setActionLabel(options.actionLabel ?? null)
      setIsStreaming(true)

      try {
        const response = await chat({
          ...req,
          mode,
          session_id: req.session_id ?? sessionIdRef.current,
        }, { signal: controller.signal, ownerId })
        if (epoch !== requestEpoch.current || controller.signal.aborted) return
        if (!response.body) throw new Error('ReadableStream not supported')
        if (mode !== 'chat') {
          setDraftOutput('')
          setSources([])
          setPhases([])
          setDraftWorkflow(req.workflow ?? null)
          setDraftSession((n) => n + 1)
        }
        startFlushing()

        for await (const event of parseSseStream(response.body)) {
          if (epoch !== requestEpoch.current || controller.signal.aborted) break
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
                  workflow: event.workflow,
                  stage: event.stage,
                  article_brief: event.article_brief,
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
            case 'brief_suggestions': {
              setBriefSuggestions(event.suggestions)
              break
            }
            case 'phase': {
              setPhases((prev) => [
                ...prev,
                {
                  agent: event.agent,
                  state: event.state,
                  meta: event.meta,
                  at: performance.now(),
                },
              ])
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
        if (epoch !== requestEpoch.current || controller.signal.aborted) return
        stopFlushing()
        if (activeModeRef.current === 'chat') {
          removeEmptyAssistantPlaceholder()
        }
        setError(e instanceof Error ? e.message : 'エラーが発生しました')
        setActionLabel(null)
        setIsStreaming(false)
      }
    },
    [
      authenticated,
      ownerId,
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
    async (
      messageId: string,
      payload: ProposePayload,
      userProfile: UserProfile | null = null,
      options: ConfirmOptions = {},
    ) => {
      setProposeStatus(messageId, 'accepted')
      const message = _composeDraftMessage(payload)
      const workflow = options.workflow ?? payload.workflow ?? 'generate_new'
      const stage = options.stage ?? payload.stage ?? (workflow === 'improve_existing' ? 'rewrite' : 'draft')
      const articleBrief = options.articleBrief ?? payload.article_brief ?? null
      await send({
        message,
        mode: 'draft',
        publisher: lastPublisherRef.current,
        topic: payload.topic,
        user_profile: userProfile,
        provider: lastProviderRef.current,
        workflow,
        stage,
        article_brief: articleBrief,
        existing_content: options.existingContent ?? null,
        revision_feedback: options.revisionFeedback ?? null,
      }, {
        showUserMessage: false,
        actionLabel: options.actionLabel ?? '記事を生成中…',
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
  }
}


function _composeDraftMessage(p: ProposePayload): string {
  const parts: string[] = [`「${p.topic}」で完成記事を生成してください。`]
  if (p.target_audience) parts.push(`対象読者: ${p.target_audience}`)
  if (p.angle) parts.push(`切り口: ${p.angle}`)
  if (p.article_brief?.content_type) parts.push(`記事タイプ: ${p.article_brief.content_type}`)
  if (p.article_brief?.reader_outcome) parts.push(`読後にできること: ${p.article_brief.reader_outcome}`)
  if (p.article_brief?.tools_used?.length) parts.push(`使ったツール: ${p.article_brief.tools_used.join(', ')}`)
  if (p.article_brief?.problem) parts.push(`問題: ${p.article_brief.problem}`)
  if (p.article_brief?.solution) parts.push(`解決: ${p.article_brief.solution}`)
  if (p.outline) parts.push(`構成案:\n${p.outline}`)
  return parts.join('\n')
}
