import {
  ArrowRight,
  ArrowUpRight,
  Check,
  FileText,
  Layers3,
  PenLine,
  Search,
} from 'lucide-react'
import Image from 'next/image'
import Link from 'next/link'
import { HeroEntrance } from './HeroEntrance'
import { MarketingNavigation } from './MarketingNavigation'
import { ScrollReveal } from './ScrollReveal'

const PRINCIPLES = [
  {
    title: 'テーマを絞る',
    description: '断片的なアイデアから、記事の焦点を見つけます。',
  },
  {
    title: '構成を組み立てる',
    description: 'ブリーフと構成案を確認してから本文へ進みます。',
  },
  {
    title: '書き手の声を残す',
    description: '経験と判断を、書き手の言葉として残します。',
  },
]

const RESEARCH_ITEMS = [
  {
    title: '読者への適合',
    description: '誰に、何を持ち帰ってほしい記事なのかを先に明確にする。',
  },
  {
    title: '内容の根拠',
    description: 'ツールや手法について、確認できる情報を執筆の土台にする。',
  },
  {
    title: '書き手らしさ',
    description: '実体験と固有の視点を残し、一般論だけの記事にしない。',
  },
]

export function HomePage() {
  return (
    <main className="home-page">
      <MarketingNavigation animateEntrance />
      <HeroEntrance />
      <ScrollReveal>
        <ProductSection />
      </ScrollReveal>
      <ScrollReveal>
        <SpecializationSection />
      </ScrollReveal>
      <ScrollReveal>
        <WorkflowSection />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchSection />
      </ScrollReveal>
      <ScrollReveal>
        <FinalCallToAction />
      </ScrollReveal>
      <HomeFooter />
    </main>
  )
}

function ProductSection() {
  return (
    <section id="product" className="home-section home-product-section">
      <div className="home-product-intro">
        <h2>実際のワークスペースで、<br />考えを記事へ。</h2>
        <div className="home-hero-actions">
          <Link href="/workspace" className="home-primary-action">
            記事を書き始める
            <ArrowRight size={17} />
          </Link>
        </div>
      </div>
      <div className="home-product-stage">
        <div className="home-product-window">
          <Image
            src="/images/workspace-preview.png"
            alt="実際の Tech Content ワークスペース画面"
            width={1280}
            height={720}
            priority={false}
          />
        </div>
      </div>
    </section>
  )
}

function SpecializationSection() {
  return (
    <section id="features" className="home-section home-specialization">
      <div className="home-section-intro">
        <h2>汎用的な文章生成ではなく、<br />技術記事を組み立てるために。</h2>
      </div>
      <div className="home-principles">
        {PRINCIPLES.map((principle) => (
          <article key={principle.title} className="home-principle-card">
            <h3>{principle.title}</h3>
            <p>{principle.description}</p>
          </article>
        ))}
      </div>
    </section>
  )
}

function WorkflowSection() {
  return (
    <section id="workflow" className="home-section home-workflow-section">
      <div className="home-section-heading-row">
        <div>
          <h2>今ある場所から、<br />迷わず始められます。</h2>
        </div>
      </div>
      <div className="home-workflow-grid">
        <WorkflowCard
          icon={<PenLine size={22} />}
          title="新しく記事を作る"
          description="メモから読者と目的を整理し、構成案を確認して本文を作ります。"
        />
        <WorkflowCard
          icon={<FileText size={22} />}
          title="既存の記事を改善"
          description="不足を見つけ、元の声を残した改善版を作ります。"
          accent
        />
      </div>
    </section>
  )
}

function WorkflowCard({
  icon,
  title,
  description,
  accent = false,
}: {
  icon: React.ReactNode
  title: string
  description: string
  accent?: boolean
}) {
  return (
    <article className={`home-workflow-card ${accent ? 'is-accent' : ''}`}>
      <div className="home-workflow-card-top">
        <div className="home-workflow-icon">{icon}</div>
      </div>
      <div>
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </article>
  )
}

function ResearchSection() {
  return (
    <section id="research" className="home-section home-research-section">
      <div className="home-research-glow" aria-hidden="true" />
      <div className="home-research-copy">
        <h2>「AI が書く」だけでは、<br />終わらせない。</h2>
        <Link href="/research" className="home-dark-action">
          研究内容を見る
          <ArrowUpRight size={16} />
        </Link>
      </div>
      <div className="home-research-items">
        {RESEARCH_ITEMS.map((item) => (
          <article key={item.title}>
            <div>
              <h3>{item.title}</h3>
              <p>{item.description}</p>
            </div>
            <Check size={18} />
          </article>
        ))}
      </div>
    </section>
  )
}

function FinalCallToAction() {
  return (
    <section className="home-final-cta">
      <div className="home-final-symbol" aria-hidden="true">
        <Layers3 size={30} />
      </div>
      <h2>白紙でも、書きかけでも。<br />次の記事を始めよう。</h2>
      <Link href="/workspace" className="home-primary-action">
        ワークスペースを開く
        <ArrowRight size={17} />
      </Link>
    </section>
  )
}

function HomeFooter() {
  return (
    <footer className="home-footer">
      <div>
        <Link href="/" className="home-brand">
          <span className="home-brand-mark">T</span>
          <span>Tech Content</span>
        </Link>
      </div>
      <div className="home-footer-links">
        <Link href="/workspace"><PenLine size={14} />ワークスペース</Link>
        <Link href="/library"><Search size={14} />ライブラリ</Link>
        <Link href="/style-guide"><FileText size={14} />スタイルガイド</Link>
      </div>
    </footer>
  )
}
