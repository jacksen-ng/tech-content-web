import Link from 'next/link'
import { LoginForm } from '@/components/auth/LoginForm'

export const dynamic = 'force-dynamic'

export default function LoginPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-ink-bg px-6">
      <div className="flex w-full max-w-sm flex-col gap-8">
        <Link href="/" className="home-brand self-start">
          <span className="home-brand-mark">T</span>
          <span>Tech Content</span>
        </Link>
        <LoginForm mode={process.env.AUTH_MODE === 'better-auth' ? 'better-auth' : 'supabase'} />
      </div>
    </main>
  )
}
