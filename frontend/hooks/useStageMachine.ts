'use client'

import { useReducer } from 'react'
import type { Stage } from '@/lib/types'

const ORDER: Stage[] = ['Gather', 'Intent', 'Draft']

type Action = { type: 'advance' } | { type: 'reset' }

function reducer(state: Stage, action: Action): Stage {
  if (action.type === 'reset') return 'Gather'
  const idx = ORDER.indexOf(state)
  if (idx < ORDER.length - 1) return ORDER[idx + 1]
  return state
}

export function useStageMachine() {
  const [stage, dispatch] = useReducer(reducer, 'Gather' as Stage)
  return {
    stage,
    advance: () => dispatch({ type: 'advance' }),
    reset: () => dispatch({ type: 'reset' }),
  }
}
