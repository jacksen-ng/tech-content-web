'use client'

import { useSyncExternalStore } from 'react'
import { authSnapshot, serverAuthSnapshot, signOut, subscribeAuth } from '@/lib/auth-session'

export function useAuthSession() {
  const state = useSyncExternalStore(subscribeAuth, authSnapshot, serverAuthSnapshot)
  return { ...state, isLoaded: state.status !== 'loading', signOut }
}
