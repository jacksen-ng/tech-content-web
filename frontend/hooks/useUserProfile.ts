'use client'

import { useCallback, useEffect, useState } from 'react'
import type { UserProfile } from '@/lib/types'

export function useUserProfile(ownerId: string) {
  const storageKey = `user_profile_v2:${ownerId}`
  const [profile, setProfileState] = useState<UserProfile | null>(null)
  const [isLoaded, setIsLoaded] = useState(false)

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(storageKey)
      if (raw) {
        setProfileState(JSON.parse(raw) as UserProfile)
      }
    } catch {
      // ignore corrupt JSON; treat as no profile
    }
    setIsLoaded(true)
  }, [storageKey])

  const setProfile = useCallback((next: UserProfile | null) => {
    setProfileState(next)
    try {
      if (next) {
        window.localStorage.setItem(storageKey, JSON.stringify(next))
      } else {
        window.localStorage.setItem(storageKey, 'null')
      }
    } catch {
      // localStorage may be disabled (Safari private mode); keep in-memory only
    }
  }, [storageKey])

  return { profile, setProfile, isLoaded }
}
