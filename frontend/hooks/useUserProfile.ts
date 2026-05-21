'use client'

import { useCallback, useEffect, useState } from 'react'
import type { UserProfile } from '@/lib/types'

const STORAGE_KEY = 'user_profile_v1'

export function useUserProfile() {
  const [profile, setProfileState] = useState<UserProfile | null>(null)
  const [isLoaded, setIsLoaded] = useState(false)

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY)
      if (raw) {
        setProfileState(JSON.parse(raw) as UserProfile)
      }
    } catch {
      // ignore corrupt JSON; treat as no profile
    }
    setIsLoaded(true)
  }, [])

  const setProfile = useCallback((next: UserProfile | null) => {
    setProfileState(next)
    try {
      if (next) {
        window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
      } else {
        window.localStorage.removeItem(STORAGE_KEY)
      }
    } catch {
      // localStorage may be disabled (Safari private mode); keep in-memory only
    }
  }, [])

  return { profile, setProfile, isLoaded }
}
