import {
  ArrowRight,
  ArrowUpRight,
  Check,
  FileText,
  Layers3,
  PenLine,
  Search,
  Sparkles,
} from 'lucide-react'
import Link from 'next/link'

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
      <HomeNavigation />
      <HeroSection />
      <SpecializationSection />
      <WorkflowSection />
      <ResearchSection />
      <FinalCallToAction />
      <HomeFooter />
    </main>
  )
}

function HomeNavigation() {
  return (
    <nav className="home-nav" aria-label="ホームページ">
      <Link href="/" className="home-brand">
        <span className="home-brand-mark">T</span>
        <span>Tech Content</span>
      </Link>
      <div className="home-nav-links">
        <a href="#features">特徴</a>
        <a href="#workflow">使い方</a>
        <a href="#research">研究背景</a>
      </div>
      <Link href="/workspace" className="home-nav-action">
        記事を書き始める
        <ArrowUpRight size={14} />
      </Link>
    </nav>
  )
}

function HeroSection() {
  return (
    <section className="home-hero">
      <div className="home-orb home-orb-left" aria-hidden="true" />
      <div className="home-orb home-orb-right" aria-hidden="true" />
      <div className="home-hero-copy home-reveal">
        <h1>
          AI コーディングの経験を、
          <span>読まれる技術記事へ。</span>
        </h1>
        <div className="home-hero-actions">
          <Link href="/workspace" className="home-primary-action">
            記事を書き始める
            <ArrowRight size={17} />
          </Link>
          <a href="#features" className="home-secondary-action">
            仕組みを見る
          </a>
        </div>
      </div>
      <WorkspacePreview />
    </section>
  )
}

function WorkspacePreview() {
  return (
    <div className="home-product-stage home-reveal home-reveal-late" aria-label="ワークスペースのイメージ">
      <div className="home-product-window">
        <div className="home-product-bar">
          <div className="home-product-brand">
            <span>T</span>
            Tech Content
          </div>
          <div className="home-product-tabs">
            <span className="is-active">ワークスペース</span>
            <span>ライブラリ</span>
            <span>スタイルガイド</span>
          </div>
          <div className="home-product-avatar">JN</div>
        </div>
        <div className="home-product-body">
          <div className="home-brief-panel">
            <div className="home-preview-heading">
              <span>新しく記事を作る</span>
              <span className="home-preview-status">ブリーフ</span>
            </div>
            <div className="home-preview-label">記事のテーマ</div>
            <div className="home-preview-input">Codex を使ったレビュー工程の設計</div>
            <div className="home-preview-grid">
              <PreviewField label="想定読者" value="AI 開発を始めたエンジニア" />
              <PreviewField label="記事の目的" value="実践手順を共有する" />
            </div>
            <div className="home-preview-label">伝えたいこと</div>
            <div className="home-preview-note">
              <span>レビューを一度きりの確認ではなく、</span>
              <span>改善ループとして設計する方法を伝える。</span>
            </div>
            <div className="home-preview-suggestion">
              <Sparkles size={14} />
              <div>
                <strong>ブリーフ候補を整理しました</strong>
                <span>読者と目的を確認して構成案へ進めます。</span>
              </div>
            </div>
            <div className="home-preview-button">構成案を作成</div>
          </div>
          <div className="home-editor-panel">
            <div className="home-editor-toolbar">
              <span>記事プレビュー</span>
              <div>
                <span className="is-active">プレビュー</span>
                <span>編集</span>
              </div>
            </div>
            <article className="home-article-preview">
              <div className="home-article-kicker">HARNESS ENGINEERING</div>
              <h2>Codex のレビューを<br />改善ループにする</h2>
              <p>
                AI コーディングでは、生成の速さだけでなく、検証をどう組み込むかが成果を左右します。
              </p>
              <div className="home-article-divider" />
              <h3>一度の確認で終わらせない</h3>
              <p>
                仕様、実装、検証を小さく往復できる状態をつくることで、レビューは次の判断につながります。
              </p>
              <div className="home-code-preview">
                <span>01</span>
                <code>requirement → implementation → verify</code>
              </div>
            </article>
          </div>
        </div>
      </div>
    </div>
  )
}

function PreviewField({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="home-preview-label">{label}</div>
      <div className="home-preview-input home-preview-input-small">{value}</div>
    </div>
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
        <Link href="/workspace" className="home-dark-action">
          ワークスペースを見る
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
