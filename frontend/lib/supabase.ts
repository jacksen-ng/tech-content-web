'use client'

/**
 * Browser-side Supabase client, created once per page session.
 *
 * The publishable key is designed to ship in the browser bundle; the
 * project's secret key is never referenced anywhere in this repo.
 *
 * The client is pinned to the implicit flow rather than PKCE. PKCE keeps
 * its code verifier in the browser that started the sign-in, so a link
 * requested on a phone and opened inside a mail app's in-app browser
 * cannot complete. Implicit flow carries the token in the URL fragment
 * and works across browsers; `/auth/callback` replaces the history entry
 * immediately so the fragment does not linger (spec 038).
 */

import { createClient, type SupabaseClient } from '@supabase/supabase-js'

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL ?? ''
const SUPABASE_PUBLISHABLE_KEY = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? ''

let client: SupabaseClient | null = null

export function isSupabaseConfigured(): boolean {
  return Boolean(SUPABASE_URL && SUPABASE_PUBLISHABLE_KEY)
}

export function getSupabase(): SupabaseClient {
  if (!isSupabaseConfigured()) {
    throw new Error(
      'Supabase is not configured: NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY must be set at build time',
    )
  }
  if (!client) {
    client = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
      auth: {
        flowType: 'implicit',
        detectSessionInUrl: true,
        persistSession: true,
        autoRefreshToken: true,
      },
    })
  }
  return client
}

/**
 * Narrow a redirect target to a same-origin path.
 *
 * The value reaches us from a query string, so an attacker could send a
 * crafted sign-in link and bounce the user off-site after login.
 *
 * This allow-lists the shape rather than denying known-bad prefixes: the
 * value must be a single slash followed by a character that is neither a
 * slash nor a backslash. Denying only `//` would still let `/\evil.com`
 * through, because browsers normalise the backslash and treat it as a
 * scheme-relative URL.
 */
const SAME_ORIGIN_PATH = /^\/(?![/\\])[^\s]*$/

export function safeRedirect(value: string | null | undefined, fallback = '/workspace'): string {
  if (!value) return fallback
  if (value === '/') return value
  return SAME_ORIGIN_PATH.test(value) ? value : fallback
}
