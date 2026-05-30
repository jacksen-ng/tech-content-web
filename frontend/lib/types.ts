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

export type UserLevel = 'beginner' | 'intermediate' | 'advanced'
export type UserRole = 'student' | 'junior' | 'mid' | 'senior' | 'other'

export type UserProfile = {
  level: UserLevel
  role?: UserRole | null
  ai_coding_tools?: string[]
  interest_topics?: string[]
}

export type LlmProvider = 'gemini' | 'openai' | 'auto'

export type ProposePayload = {
  topic: string
  outline?: string | null
  target_audience?: string | null
  angle?: string | null
}

export type ProposeStatus = 'pending' | 'accepted' | 'declined'

export type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: ChatSource[]
  propose?: ProposePayload
  proposeStatus?: ProposeStatus
  providerSwitchedTo?: 'gemini' | 'openai'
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
  | { type: 'provider_switch'; provider: 'gemini' | 'openai' }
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
}
