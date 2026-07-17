import { ArrowRight } from 'lucide-react'
import Link from 'next/link'

export function MarketingNavigation({
  currentPage = 'home',
  animateEntrance = false,
}: {
  currentPage?: 'home' | 'research'
  animateEntrance?: boolean
}) {
  return (
    <nav className={`home-nav ${animateEntrance ? 'is-entrance' : ''}`} aria-label="公開ページ">
      <Link href="/" className="home-brand">
        <span className="home-brand-mark">T</span>
        <span>Tech Content</span>
      </Link>
      <div className="home-nav-links">
        <Link
          href="/research"
          className={`home-nav-research ${currentPage === 'research' ? 'is-current' : ''}`}
          aria-current={currentPage === 'research' ? 'page' : undefined}
        >
          研究について
        </Link>
        <Link href="/workspace" className="home-nav-action">
          記事を書き始める
          <ArrowRight size={14} />
        </Link>
      </div>
    </nav>
  )
}
