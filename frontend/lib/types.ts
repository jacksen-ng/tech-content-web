export type Stage = 'Gather' | 'Intent' | 'Draft'

export type PublisherKey = 'anthropic' | 'openai' | 'google'

export type PublisherSummary = {
  key: PublisherKey
  display_name: string
  post_count: number
  latest_scraped_at: string | null
}

export type PostSummary = {
  publisher: PublisherKey
  source: string
  slug: string
  title: string
  url: string
  published_at: string | null
  scraped_at: string
}

export type PostDetail = PostSummary & {
  body_md: string
}

export type Availability = 'public' | 'preview' | 'restricted' | 'unknown'

export type ChatSource = {
  title: string
  url: string
  publisher: string
  availability?: Availability
  published_at?: string | null
}

export type ChatMode = 'chat' | 'draft' | 'explore' | 'optimize'
export type WorkflowKind = 'generate_new' | 'improve_existing'
export type WorkflowStage =
  | 'intake'
  | 'brief'
  | 'brief_suggest'
  | 'outline'
  | 'support'
  | 'propose_draft'
  | 'draft'
  | 'ingest'
  | 'analyze'
  | 'advice'
  | 'rewrite'
  | 'compare'

export type UserLevel = 'beginner' | 'intermediate' | 'advanced'
export type UserRole = 'student' | 'junior' | 'mid' | 'senior' | 'other'

export type UserProfile = {
  level: UserLevel
  role?: UserRole | null
  ai_coding_tools?: string[]
  interest_topics?: string[]
}

export type LlmProvider = 'gemini' | 'openai' | 'claude' | 'auto'

export const PRACTICE_KEYS = [
  'prerequisites',
  'environment',
  'verification_method',
  'actual_result',
  'limitations',
] as const

export type ArticleBrief = {
  topic?: string | null
  key_message?: string | null
  content_type?: string | null
  target_readers?: string | null
  purpose?: string | null
  reader_outcome?: string | null
  tools_used?: string[]
  problem?: string | null
  solution?: string | null
  code_strategy?: string | null
  visual_plan?: string | null
  outline?: string | null
  prerequisites?: string | null
  environment?: string | null
  verification_method?: string | null
  actual_result?: string | null
  limitations?: string | null
}

export type ProposePayload = {
  topic: string
  outline?: string | null
  target_audience?: string | null
  angle?: string | null
  workflow?: WorkflowKind | null
  stage?: WorkflowStage | null
  article_brief?: ArticleBrief | null
}

export type BriefSuggestions = {
  topics?: string[]
  purposes?: string[]
  problems?: string[]
  solutions?: string[]
  target_readers?: string[]
  tools_used?: string[]
  key_messages?: string[]
  article_brief?: ArticleBrief | null
}

export type ProposeStatus = 'pending' | 'accepted' | 'declined'

export type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  presentation?: 'chat' | 'workflow'
  workflowStage?: WorkflowStage | null
  sources?: ChatSource[]
  propose?: ProposePayload
  proposeStatus?: ProposeStatus
  providerSwitchedTo?: 'gemini' | 'openai'
}

export type PhaseAgent = 'main' | 'knowledge' | 'content'
export type PhaseState = 'active' | 'done'
export type PhaseMeta = { sources?: number; chars?: number; notices?: string[] }

export type GenerationPhase = {
  agent: PhaseAgent
  state: PhaseState
  meta?: PhaseMeta
  at: number
}

export type FindingAxis = 'structural' | 'audience' | 'performance'

export type Finding = {
  axis: FindingAxis
  value: number
  explanation: string
}

export type SseEvent =
  | { type: 'session'; session_id: string }
  | { type: 'token'; text: string }
  | { type: 'tool_call'; name: string; args: unknown }
  | {
      type: 'source'
      title: string
      url: string
      publisher: string
      availability?: Availability
      published_at?: string | null
    }
  | ({ type: 'propose' } & ProposePayload)
  | { type: 'brief_suggestions'; suggestions: BriefSuggestions }
  | { type: 'provider_switch'; provider: 'gemini' | 'openai' }
  | { type: 'phase'; agent: PhaseAgent; state: PhaseState; meta?: PhaseMeta }
  | { type: 'error'; message: string }
  | { type: 'done' }

export type ChatRequest = {
  session_id?: string | null
  message: string
  publisher?: PublisherKey | null
  topic?: string | null
  mode?: ChatMode
  web_search?: boolean
  user_profile?: UserProfile | null
  provider?: LlmProvider
  workflow?: WorkflowKind | null
  stage?: WorkflowStage | null
  existing_content?: string | null
  article_brief?: ArticleBrief | null
  revision_feedback?: string | null
}
