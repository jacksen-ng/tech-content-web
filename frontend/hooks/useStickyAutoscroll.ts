'use client'

import { useCallback, useEffect, useRef } from 'react'

export function useStickyAutoscroll<T extends HTMLElement>(
  trigger: string | number,
  bottomThreshold: number = 64,
) {
  const containerRef = useRef<T | null>(null)
  const stickToBottomRef = useRef(true)

  const updateStickState = useCallback(() => {
    const container = containerRef.current
    if (!container) return
    const distance = container.scrollHeight - container.scrollTop - container.clientHeight
    stickToBottomRef.current = distance <= bottomThreshold
  }, [bottomThreshold])

  const handleScroll = useCallback(() => {
    updateStickState()
  }, [updateStickState])

  useEffect(() => {
    const container = containerRef.current
    if (!container || !stickToBottomRef.current) return
    const frame = requestAnimationFrame(() => {
      container.scrollTop = container.scrollHeight
    })
    return () => cancelAnimationFrame(frame)
  }, [trigger])

  return {
    containerRef,
    handleScroll,
  }
}
