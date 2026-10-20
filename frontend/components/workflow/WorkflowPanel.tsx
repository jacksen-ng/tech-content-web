'use client'

import { ArrowRight, Code2, FileText, Image as ImageIcon, ListChecks, LoaderCircle, PenLine, Sparkles } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import type { ArticleBrief, BriefSuggestions, ChatMessage, LlmProvider, ProposePayload, WorkflowKind } from '@/lib/types'
import { ConversationList } from '@/components/intent/ConversationList'
import { ModelSelector } from '@/components/workflow/ModelSelector'
import { MessageSources } from '@/components/output/MessageSources'
import { PromptProposalCard } from '@/components/intent/PromptProposalCard'

type BriefInputMode = 'idea' | 'fragments'

type PracticeKey = 'prerequisites' | 'environment' | 'verification_method' | 'actual_result' | 'limitations'

interface WorkflowPanelProps {
  workflow: WorkflowKind | null
  articleBrief: ArticleBrief
  briefSuggestions: BriefSuggestions | null
  briefInputMode: BriefInputMode
  topicNotes: string
  existingContent: string
  conversation: ChatMessage[]
  actionLabel: string | null
  isStreaming: boolean
  provider: LlmProvider
  onSelectWorkflow: (workflow: WorkflowKind) => void
  onProviderChange: (provider: LlmProvider) => void
  onBriefInputModeChange: (mode: BriefInputMode) => void
  onBriefChange: (next: ArticleBrief) => void
  onTopicNotesChange: (next: string) => void
  onExistingContentChange: (next: string) => void
  onSuggestBrief: () => void
  onGenerateOutline: () => void
  onAnalyzeExisting: () => void
  onAcceptPropose: (messageId: string, payload: ProposePayload) => void
  onDeclinePropose: (messageId: string) => void
}

const CONTENT_TYPES = [
  'チュートリアル',
  '技術ブログ',
  'トラブルシュート',
  '学習メモ',
  'プロジェクト紹介',
  '比較記事',
]

const PRACTICE_FIELDS: { key: PracticeKey; label: string; placeholder: string }[] = [
  { key: 'prerequisites', label: '前提知識', placeholder: '例: Git と npm の基本操作ができる' },
  { key: 'environment', label: '実行環境・バージョン', placeholder: '例: macOS 15 / Node.js 24 / Claude Code 2.1' },
  { key: 'verification_method', label: '確認方法', placeholder: '例: npm test を実行し、すべてのテストが通ることを確認する' },
  { key: 'actual_result', label: '実際の結果', placeholder: '例: 12 件のテストがすべて成功した' },
  { key: 'limitations', label: '適用できない条件', placeholder: '例: Windows では未検証' },
]

const FOLLOW_UP_KEYS: PracticeKey[] = ['environment', 'verification_method']

const AUDIENCE_OPTIONS = [
  'AI 開発を始めたエンジニア',
  'フロントエンド開発者',
  '学生',
  '個人開発者',
  'チームの開発者',
  '初心者',
]

const TOOL_OPTIONS = [
  'Claude Code',
  'Cursor',
  'GitHub Copilot',
  'Codex',
  'ChatGPT',
  'Gemini CLI',
  'Cline',
  'Windsurf',
  'Devin',
]

const CODE_STRATEGIES = [
  'コードなし',
  '短いコード例',
  '実行できるサンプル',
  'Before / After の差分',
]

const VISUAL_PLANS = [
  '図解なし',
  'スクリーンショット',
  '概念図',
  'ワークフロー図',
]

const LOADING_BRIEF = 'AI がブリーフ候補を作成中…'
const LOADING_OUTLINE = 'AI が構成案を作成中…'
const LOADING_ANALYZE = 'AI が内容を分析中…'

export function WorkflowPanel({
  workflow,
  articleBrief,
  briefSuggestions,
  briefInputMode,
  topicNotes,
  existingContent,
  conversation,
  actionLabel,
  isStreaming,
  provider,
  onSelectWorkflow,
  onProviderChange,
  onBriefInputModeChange,
  onBriefChange,
  onTopicNotesChange,
  onExistingContentChange,
  onSuggestBrief,
  onGenerateOutline,
  onAnalyzeExisting,
  onAcceptPropose,
  onDeclinePropose,
}: WorkflowPanelProps) {
  const scrollContainerRef = useRef<HTMLDivElement>(null)
  const workflowMessages = conversation.filter(isVisibleWorkflowMessage)
  const chatMessages = conversation.filter((message) => message.presentation !== 'workflow')
  const latestWorkflowMessage = workflowMessages[workflowMessages.length - 1]
  const workflowScrollTrigger = actionLabel || workflowMessages.length > 0
    ? [
        actionLabel ?? '',
        workflowMessages.length,
        latestWorkflowMessage?.id ?? '',
        latestWorkflowMessage?.content.length ?? 0,
        latestWorkflowMessage?.propose ? 'propose' : '',
      ].join(':')
    : ''

  useEffect(() => {
    if (!workflowScrollTrigger) return
    const container = scrollContainerRef.current
    if (!container) return
    container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' })
  }, [workflowScrollTrigger])

  return (
    <div className="flex h-full w-[420px] flex-shrink-0 flex-col border-r border-app-line bg-app-panel/80">
      <div ref={scrollContainerRef} className="flex-1 overflow-y-auto px-7 py-7">
        {!workflow ? (
          <WorkflowSelector onSelectWorkflow={onSelectWorkflow} disabled={isStreaming} />
        ) : (
          <div className="space-y-6">
            <WorkflowHeader workflow={workflow} onSwitch={() => onSelectWorkflow(workflow === 'generate_new' ? 'improve_existing' : 'generate_new')} />
            {workflow === 'generate_new' ? (
              <GeneratePanel
                articleBrief={articleBrief}
                briefSuggestions={briefSuggestions}
                briefInputMode={briefInputMode}
                topicNotes={topicNotes}
                isStreaming={isStreaming}
                actionLabel={actionLabel}
                onBriefInputModeChange={onBriefInputModeChange}
                onBriefChange={onBriefChange}
                onTopicNotesChange={onTopicNotesChange}
                onSuggestBrief={onSuggestBrief}
                onGenerateOutline={onGenerateOutline}
              />
            ) : (
              <ImprovePanel
                articleBrief={articleBrief}
                existingContent={existingContent}
                isStreaming={isStreaming}
                actionLabel={actionLabel}
                onBriefChange={onBriefChange}
                onExistingContentChange={onExistingContentChange}
                onAnalyzeExisting={onAnalyzeExisting}
              />
            )}
            {actionLabel && <ActionStatus label={actionLabel} />}
            {workflowMessages.length > 0 && (
              <WorkflowResults
                messages={workflowMessages}
                onAcceptPropose={onAcceptPropose}
                onDeclinePropose={onDeclinePropose}
              />
            )}
            {chatMessages.length > 0 && (
              <ConversationList
                messages={chatMessages}
                onAcceptPropose={onAcceptPropose}
                onDeclinePropose={onDeclinePropose}
              />
            )}
          </div>
        )}
      </div>

      <div className="mx-5 mb-5 rounded-xl border border-app-line bg-white/70 px-4 py-3">
        <div className="flex items-center justify-between">
          <span className="text-xs text-ink-muted">モデル</span>
          <ModelSelector
            provider={provider}
            onProviderChange={onProviderChange}
            disabled={isStreaming}
          />
        </div>
      </div>
    </div>
  )
}

function WorkflowResults({
  messages,
  onAcceptPropose,
  onDeclinePropose,
}: {
  messages: ChatMessage[]
  onAcceptPropose: (messageId: string, payload: ProposePayload) => void
  onDeclinePropose: (messageId: string) => void
}) {
  return (
    <div className="space-y-4 border-t border-ink-border pt-4">
      {messages.map((message) => (
        <WorkflowResult
          key={message.id}
          message={message}
          onAcceptPropose={onAcceptPropose}
          onDeclinePropose={onDeclinePropose}
        />
      ))}
    </div>
  )
}

function WorkflowResult({
  message,
  onAcceptPropose,
  onDeclinePropose,
}: {
  message: ChatMessage
  onAcceptPropose: (messageId: string, payload: ProposePayload) => void
  onDeclinePropose: (messageId: string) => void
}) {
  const content = message.content.trim()
  const sources = message.sources ?? []
  const switchedTo = message.providerSwitchedTo
  const propose = message.propose

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-1.5 text-xs font-semibold text-ink-text">
        <Sparkles size={13} className="text-accent" />
        <span>{workflowResultTitle(message.workflowStage)}</span>
      </div>
      {content && (
        <div className="whitespace-pre-wrap rounded-md bg-ink-surface px-3 py-2.5 text-xs leading-relaxed text-ink-text">
          {content}
        </div>
      )}
      {switchedTo && (
        <div className="text-xs text-ink-muted">
          {switchedTo === 'openai'
            ? 'Gemini 上限により OpenAI に切替'
            : `${switchedTo} に切替`}
        </div>
      )}
      {propose && (
        <PromptProposalCard
          payload={propose}
          status={message.proposeStatus ?? 'pending'}
          onAccept={() => onAcceptPropose(message.id, propose)}
          onDecline={() => onDeclinePropose(message.id)}
        />
      )}
      {sources.length > 0 && <MessageSources sources={sources} />}
    </div>
  )
}

function isVisibleWorkflowMessage(message: ChatMessage): boolean {
  if (message.role !== 'assistant' || message.presentation !== 'workflow') return false
  if (
    message.workflowStage === 'brief_suggest'
    && !message.propose
    && !message.providerSwitchedTo
    && (message.sources ?? []).length === 0
  ) {
    return false
  }
  return Boolean(
    message.content.trim()
    || message.propose
    || message.providerSwitchedTo
    || (message.sources ?? []).length > 0,
  )
}

function workflowResultTitle(stage: ChatMessage['workflowStage']): string {
  switch (stage) {
    case 'outline':
      return '構成案'
    case 'analyze':
    case 'advice':
      return '改善方針'
    case 'propose_draft':
      return '記事生成の提案'
    case 'brief_suggest':
      return 'ブリーフ候補'
    default:
      return 'AI の提案'
  }
}

function WorkflowSelector({
  onSelectWorkflow,
  disabled,
}: {
  onSelectWorkflow: (workflow: WorkflowKind) => void
  disabled: boolean
}) {
  return (
    <div>
      <div className="mb-7">
        <h2 className="text-[26px] font-semibold tracking-[-0.045em] text-ink-text">
          どのように始めますか？
        </h2>
      </div>
      <div className="space-y-3">
      <button
        type="button"
        onClick={() => onSelectWorkflow('improve_existing')}
        disabled={disabled}
        className="pressable-card group w-full rounded-2xl border border-app-line bg-white/80 p-5 text-left shadow-sm hover:border-accent/25 hover:bg-white hover:shadow-md disabled:opacity-50"
      >
        <div className="flex items-start justify-between">
          <div className="grid h-10 w-10 place-items-center rounded-xl border border-app-line bg-ink-surface text-ink-text">
            <FileText size={18} />
          </div>
          <ArrowRight size={16} className="mt-1 text-ink-muted transition-transform group-hover:translate-x-1" />
        </div>
        <div className="mt-7 text-[15px] font-semibold tracking-tight text-ink-text">既存の記事を改善</div>
      </button>
      <button
        type="button"
        onClick={() => onSelectWorkflow('generate_new')}
        disabled={disabled}
        className="pressable-card group w-full rounded-2xl border border-app-line bg-[linear-gradient(145deg,#f6f5ff,#ffffff)] p-5 text-left shadow-sm hover:border-accent/25 hover:shadow-md disabled:opacity-50"
      >
        <div className="flex items-start justify-between">
          <div className="grid h-10 w-10 place-items-center rounded-xl border border-accent/10 bg-white text-accent">
            <PenLine size={18} />
          </div>
          <ArrowRight size={16} className="mt-1 text-ink-muted transition-transform group-hover:translate-x-1" />
        </div>
        <div className="mt-7 text-[15px] font-semibold tracking-tight text-ink-text">新しく記事を作る</div>
      </button>
      </div>
    </div>
  )
}

function WorkflowHeader({
  workflow,
  onSwitch,
}: {
  workflow: WorkflowKind
  onSwitch: () => void
}) {
  return (
    <div className="flex items-center justify-between gap-3 border-b border-app-line pb-4">
      <div>
        <div className="app-page-eyebrow">ACTIVE WORKFLOW</div>
        <h3 className="mt-2 text-lg font-semibold tracking-tight text-ink-text">
          {workflow === 'generate_new' ? '新しく記事を作る' : '既存の記事を改善'}
        </h3>
      </div>
      <button
        type="button"
        onClick={onSwitch}
        className="pressable shrink-0 rounded-full border border-app-line bg-white px-3 py-1.5 text-xs text-ink-text shadow-sm hover:bg-ink-surface"
      >
        切替
      </button>
    </div>
  )
}

function GeneratePanel({
  articleBrief,
  briefSuggestions,
  briefInputMode,
  topicNotes,
  isStreaming,
  actionLabel,
  onBriefInputModeChange,
  onBriefChange,
  onTopicNotesChange,
  onSuggestBrief,
  onGenerateOutline,
}: {
  articleBrief: ArticleBrief
  briefSuggestions: BriefSuggestions | null
  briefInputMode: BriefInputMode
  topicNotes: string
  isStreaming: boolean
  actionLabel: string | null
  onBriefInputModeChange: (mode: BriefInputMode) => void
  onBriefChange: (next: ArticleBrief) => void
  onTopicNotesChange: (next: string) => void
  onSuggestBrief: () => void
  onGenerateOutline: () => void
}) {
  const [followUpOpen, setFollowUpOpen] = useState(false)
  const [followUpAcknowledged, setFollowUpAcknowledged] = useState(false)
  const missingFollowUp = FOLLOW_UP_KEYS.filter((key) => !articleBrief[key]?.trim())
  const outlineBlocked = isStreaming || (!topicNotes.trim() && !articleBrief.topic?.trim())

  const handleOutlineClick = () => {
    if (missingFollowUp.length > 0 && !followUpAcknowledged) {
      setFollowUpOpen(true)
      return
    }
    onGenerateOutline()
  }

  const handleFillIn = () => {
    setFollowUpOpen(false)
    const target = missingFollowUp[0]
    if (target) document.getElementById(`practice-${target}`)?.focus()
  }

  const handleProceedUnverified = () => {
    setFollowUpOpen(false)
    setFollowUpAcknowledged(true)
    onGenerateOutline()
  }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 rounded-xl bg-black/[0.045] p-1">
        <ModeButton
          active={briefInputMode === 'idea'}
          disabled={isStreaming}
          onClick={() => onBriefInputModeChange('idea')}
        >
          アイデアがある
        </ModeButton>
        <ModeButton
          active={briefInputMode === 'fragments'}
          disabled={isStreaming}
          onClick={() => onBriefInputModeChange('fragments')}
        >
          断片メモから作る
        </ModeButton>
      </div>
      <textarea
        value={topicNotes}
        onChange={(e) => onTopicNotesChange(e.target.value)}
        disabled={isStreaming}
        placeholder={briefInputMode === 'idea'
          ? '記事にしたいアイデアや仮タイトルを書いてください。'
          : '試したこと、エラー、使ったツール、メモを断片のまま貼ってください。'}
        className="h-32 w-full resize-none rounded-xl border border-app-line bg-white/85 p-3.5 text-sm leading-relaxed text-ink-text shadow-inner focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60"
      />
      <button
        type="button"
        onClick={onSuggestBrief}
        disabled={isStreaming || (!topicNotes.trim() && !articleBrief.topic?.trim())}
        className="pressable inline-flex w-full items-center justify-center gap-1.5 rounded-full border border-app-line bg-white px-4 py-2.5 text-xs font-medium text-ink-text shadow-sm hover:bg-ink-surface disabled:opacity-50"
      >
        <Sparkles size={13} />
        <span>{actionLabel === LOADING_BRIEF ? LOADING_BRIEF : 'ブリーフ候補を作る'}</span>
      </button>
      <BriefFields
        articleBrief={articleBrief}
        briefSuggestions={briefSuggestions}
        onBriefChange={onBriefChange}
        disabled={isStreaming}
      />
      {followUpOpen && (
        <div className="space-y-3 rounded-xl border border-app-line bg-white/85 p-4">
          <p className="text-sm leading-relaxed text-ink-text">
            実行環境と確認方法が未入力です。読者が同じ結果を再現できるよう、分かる範囲で入力してください。
          </p>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={handleFillIn}
              disabled={isStreaming}
              className="pressable rounded-full bg-ink-text px-4 py-2 text-xs font-medium text-white shadow-sm hover:bg-black disabled:opacity-60"
            >
              入力する
            </button>
            <button
              type="button"
              onClick={handleProceedUnverified}
              disabled={outlineBlocked}
              className="pressable rounded-full border border-app-line bg-white px-4 py-2 text-xs font-medium text-ink-text shadow-sm hover:bg-ink-surface disabled:opacity-50"
            >
              未確認のまま進む
            </button>
          </div>
        </div>
      )}
      <button
        type="button"
        onClick={handleOutlineClick}
        disabled={outlineBlocked || followUpOpen}
        className="pressable w-full rounded-full bg-ink-text px-4 py-2.5 text-xs font-medium text-white shadow-sm hover:bg-black disabled:bg-ink-muted disabled:opacity-60"
      >
        {actionLabel === LOADING_OUTLINE ? LOADING_OUTLINE : '構成案を作る'}
      </button>
    </div>
  )
}

function ImprovePanel({
  articleBrief,
  existingContent,
  isStreaming,
  actionLabel,
  onBriefChange,
  onExistingContentChange,
  onAnalyzeExisting,
}: {
  articleBrief: ArticleBrief
  existingContent: string
  isStreaming: boolean
  actionLabel: string | null
  onBriefChange: (next: ArticleBrief) => void
  onExistingContentChange: (next: string) => void
  onAnalyzeExisting: () => void
}) {
  return (
    <div className="space-y-4">
      <textarea
        value={existingContent}
        onChange={(e) => onExistingContentChange(e.target.value)}
        disabled={isStreaming}
        placeholder="改善したい Markdown または本文を貼り付けてください。"
        className="h-44 w-full resize-none rounded-xl border border-app-line bg-white/85 p-3.5 text-sm leading-relaxed text-ink-text shadow-inner focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60"
      />
      <BriefFields articleBrief={articleBrief} onBriefChange={onBriefChange} disabled={isStreaming} compact />
      <button
        type="button"
        onClick={onAnalyzeExisting}
        disabled={isStreaming || !existingContent.trim()}
        className="pressable w-full rounded-full bg-ink-text px-4 py-2.5 text-xs font-medium text-white shadow-sm hover:bg-black disabled:bg-ink-muted disabled:opacity-60"
      >
        {actionLabel === LOADING_ANALYZE ? LOADING_ANALYZE : '分析する'}
      </button>
    </div>
  )
}

function ActionStatus({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-2 rounded-xl border border-accent/15 bg-accent-soft px-3.5 py-3 text-xs font-medium text-ink-text">
      <LoaderCircle size={14} className="animate-spin text-accent" />
      <span>{label}</span>
    </div>
  )
}

function BriefFields({
  articleBrief,
  briefSuggestions,
  onBriefChange,
  disabled,
  compact = false,
}: {
  articleBrief: ArticleBrief
  briefSuggestions?: BriefSuggestions | null
  onBriefChange: (next: ArticleBrief) => void
  disabled: boolean
  compact?: boolean
}) {
  const update = (key: keyof ArticleBrief, value: string | string[]) => {
    onBriefChange({ ...articleBrief, [key]: value })
  }

  return (
    <div className="space-y-3">
      {!compact && (
        <CandidateField
          label="トピック"
          value={articleBrief.topic ?? ''}
          suggestions={briefSuggestions?.topics}
          disabled={disabled}
          onChange={(value) => update('topic', value)}
        />
      )}
      {!compact && (
        <CandidateField
          label="一番伝えたいこと"
          value={articleBrief.key_message ?? ''}
          suggestions={briefSuggestions?.key_messages}
          disabled={disabled}
          multiline
          placeholder="例: AI に頼む前に、誰のどんな困りごとを解決するかを一文で決める"
          onChange={(value) => update('key_message', value)}
        />
      )}
      <Field label="記事タイプ" icon={<ListChecks size={13} />}>
        <select
          value={articleBrief.content_type ?? ''}
          onChange={(e) => update('content_type', e.target.value)}
          disabled={disabled}
          className="field-input"
        >
          <option value="">選択しない</option>
          {CONTENT_TYPES.map((type) => (
            <option key={type} value={type}>{type}</option>
          ))}
        </select>
      </Field>
      <CandidateField
        label="想定読者"
        value={articleBrief.target_readers ?? ''}
        suggestions={[...AUDIENCE_OPTIONS, ...(briefSuggestions?.target_readers ?? [])]}
        disabled={disabled}
        placeholder="例: AI 開発を始めた中級エンジニア"
        onChange={(value) => update('target_readers', value)}
      />
      <CandidateField
        label="目的"
        value={articleBrief.purpose ?? ''}
        suggestions={briefSuggestions?.purposes}
        disabled={disabled}
        placeholder="例: エラー解決手順を共有する"
        onChange={(value) => update('purpose', value)}
      />
      {!compact && (
        <>
          <Field label="使ったツール">
            <ChipGroup
              values={[...TOOL_OPTIONS, ...(briefSuggestions?.tools_used ?? [])]}
              selected={articleBrief.tools_used ?? []}
              disabled={disabled}
              onToggle={(tool) => {
                const current = articleBrief.tools_used ?? []
                update('tools_used', current.includes(tool)
                  ? current.filter((item) => item !== tool)
                  : [...current, tool])
              }}
            />
            <input
              value={(articleBrief.tools_used ?? []).join(', ')}
              onChange={(e) => update('tools_used', e.target.value.split(',').map((item) => item.trim()).filter(Boolean))}
              disabled={disabled}
              placeholder="Claude Code, Cursor"
              className="field-input"
            />
          </Field>
          <CandidateField
            label="問題"
            value={articleBrief.problem ?? ''}
            suggestions={briefSuggestions?.problems}
            disabled={disabled}
            multiline
            onChange={(value) => update('problem', value)}
          />
          <CandidateField
            label="解決"
            value={articleBrief.solution ?? ''}
            suggestions={briefSuggestions?.solutions}
            disabled={disabled}
            multiline
            onChange={(value) => update('solution', value)}
          />
          <div className="space-y-3 pt-2">
            <span className="block text-xs font-semibold tracking-wide text-ink-text">実践情報</span>
            {PRACTICE_FIELDS.map((field) => (
              <Field key={field.key} label={field.label}>
                <textarea
                  id={`practice-${field.key}`}
                  value={articleBrief[field.key] ?? ''}
                  onChange={(e) => update(field.key, e.target.value)}
                  disabled={disabled}
                  placeholder={field.placeholder}
                  className="field-input min-h-20 resize-none leading-relaxed"
                />
              </Field>
            ))}
          </div>
          <Field label="コード方針" icon={<Code2 size={13} />}>
            <select
              value={articleBrief.code_strategy ?? ''}
              onChange={(e) => update('code_strategy', e.target.value)}
              disabled={disabled}
              className="field-input"
            >
              <option value="">選択しない</option>
              {CODE_STRATEGIES.map((strategy) => (
                <option key={strategy} value={strategy}>{strategy}</option>
              ))}
            </select>
          </Field>
          <Field label="図解方針" icon={<ImageIcon size={13} />}>
            <select
              value={articleBrief.visual_plan ?? ''}
              onChange={(e) => update('visual_plan', e.target.value)}
              disabled={disabled}
              className="field-input"
            >
              <option value="">選択しない</option>
              {VISUAL_PLANS.map((plan) => (
                <option key={plan} value={plan}>{plan}</option>
              ))}
            </select>
          </Field>
        </>
      )}
    </div>
  )
}

function ModeButton({
  active,
  disabled,
  onClick,
  children,
}: {
  active: boolean
  disabled: boolean
  onClick: () => void
  children: ReactNode
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={`pressable rounded-lg px-3 py-2 text-xs font-medium disabled:opacity-50 ${
        active
          ? 'bg-white text-ink-text shadow-sm'
          : 'text-ink-muted hover:text-ink-text'
      }`}
    >
      {children}
    </button>
  )
}

function CandidateField({
  label,
  value,
  suggestions,
  disabled,
  placeholder = '候補を作るか、自分で書いてください。',
  multiline = false,
  onChange,
}: {
  label: string
  value: string
  suggestions?: string[]
  disabled: boolean
  placeholder?: string
  multiline?: boolean
  onChange: (value: string) => void
}) {
  const options = uniqueValues(suggestions ?? [])
  return (
    <Field label={label}>
      {options.length > 0 && (
        <ChipGroup
          values={options}
          selected={value ? [value] : []}
          disabled={disabled}
          onToggle={(next) => onChange(next)}
        />
      )}
      {multiline ? (
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          placeholder={placeholder}
          className="field-input min-h-20 resize-none leading-relaxed"
        />
      ) : (
        <input
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          placeholder={placeholder}
          className="field-input"
        />
      )}
    </Field>
  )
}

function ChipGroup({
  values,
  selected,
  disabled,
  onToggle,
}: {
  values: string[]
  selected: string[]
  disabled: boolean
  onToggle: (value: string) => void
}) {
  const options = uniqueValues(values)
  if (options.length === 0) return null
  return (
    <div className="mb-2 flex flex-wrap gap-1.5">
      {options.map((value) => {
        const active = selected.includes(value)
        return (
          <button
            type="button"
            key={value}
            onClick={() => onToggle(value)}
            disabled={disabled}
            className={`pressable rounded-full border px-2.5 py-1 text-[11px] disabled:opacity-50 ${
              active
                ? 'border-ink-text bg-ink-text text-white'
                : 'border-app-line bg-white/80 text-ink-text hover:bg-white'
            }`}
          >
            {value}
          </button>
        )
      })}
    </div>
  )
}

function Field({ label, icon, children }: { label: string; icon?: ReactNode; children: ReactNode }) {
  return (
    <label className="block space-y-1.5">
      <span className="flex items-center gap-1.5 text-[11px] font-semibold tracking-wide text-ink-muted">
        {icon}
        {label}
      </span>
      {children}
    </label>
  )
}

function uniqueValues(values: string[]): string[] {
  const seen = new Set<string>()
  return values.filter((value) => {
    const trimmed = value.trim()
    if (!trimmed || seen.has(trimmed)) return false
    seen.add(trimmed)
    return true
  })
}
