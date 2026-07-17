import { ArrowRight, ArrowUpRight } from 'lucide-react'
import Link from 'next/link'
import { MarketingNavigation } from '@/components/home/MarketingNavigation'
import { ScrollReveal } from '@/components/home/ScrollReveal'

const RESEARCH_QUESTIONS = [
  '著者の到達度や公開条件を統制した後でも、記事の内容特徴は Qiita の「いいね数」の差異に追加的な説明力を持つか。',
  'AI コーディング領域では、どの構造的特徴がコミュニティ反応と関連するか。',
  '得られた関連知見を、因果的な「いいね最適化」にせず、書き手が判断できる執筆支援へどう接続するか。',
]

const POSITIONING_TABLE = [
  {
    dimension: '対象プラットフォーム',
    prior: 'Stack Overflow などの Q&A・議論型が中心',
    ours: '記事型の Qiita を対象とし、完結した記事への反応を扱う',
  },
  {
    dimension: '言語圏',
    prior: '英語圏コミュニティが中心',
    ours: '日本語のエンジニアコミュニティ',
  },
  {
    dimension: '対象分野',
    prior: 'プログラミング全般',
    ours: 'AI コーディング／Vibe Coding に限定',
  },
  {
    dimension: '著者要因の扱い',
    prior: '評判と人気の関連の報告にとどまる',
    ours: '統制変数として先に投入し、内容特徴の追加的説明力を検討',
  },
  {
    dimension: '執筆支援への接続',
    prior: '文書の自動生成・自動評価が中心',
    ours: '知見を人が判断できる執筆支援の設計原則へ接続',
  },
]

const POSITIONING_CONTRASTS = [
  {
    label: '知識共有研究',
    value: 'Q&A や議論を扱う既存研究に対し、記事という完結した知識単位へのコミュニティ反応を扱います。',
  },
  {
    label: '反応要因研究',
    value: '著者の評判が人気と関連するという知見を、本研究では統制すべき外的要因として研究設計に組み込みます。',
  },
  {
    label: '記事特徴研究',
    value: '英語圏 Q&A の個別特徴の分析に対し、外的要因を統制した後の内容特徴の追加的な説明力を検討します。',
  },
  {
    label: '文書生成研究',
    value: '文書の自動生成と評価に対し、コミュニティ反応の実証知見を人が確認できる執筆支援の設計原則へ接続します。',
  },
]

const STUDY_ROWS = [
  {
    label: '対象データ',
    value: 'Qiita の AI コーディング／Vibe Coding 関連 9 タグ、2025 年以降の記事',
  },
  {
    label: '標本',
    value: '重複除去後の母集団 8,242 記事から、固定シードの単純無作為抽出で 1,000 記事',
  },
  {
    label: '目的変数',
    value: 'log(1 + いいね数)。記事品質ではなく、コミュニティ反応の一指標として扱う',
  },
  {
    label: '分析方法',
    value: '階層的重回帰。第 1 ブロックで外的要因（フォロワー数、投稿時間帯、曜日、経過日数）を投入し、第 2 ブロックで内容特徴（本文長、コードブロック数、見出し数、外部リンク数、画像数、タグ数）を追加',
  },
  {
    label: '頑健性確認',
    value: '上位 1% 除外、分位点回帰、ロジスティック回帰、多重共線性の確認（VIF < 5）',
  },
]

const FINDINGS = [
  {
    title: '内容特徴には追加的な説明力が残った',
    description: '外的要因を先に統制した後、内容特徴を追加したときの ΔR² は 0.071 だった。これは因果効果や将来の反応予測を意味しない。',
  },
  {
    title: '著者の到達度を分けて考える必要がある',
    description: 'フォロワー数は最も強い関連を示した（β = +0.38）。著者の技術力や記事品質ではなく、既存のオーディエンス規模として解釈する。',
  },
  {
    title: '構成とコード量は同じ意味を持たない',
    description: '見出し数は正の関連（高反応帯では 0.11 → 0.49 に増幅）、コードブロック数は負の関連（β = −0.21）を示した。コードを増やす指示ではなく、目的や前提を説明できる構成へ接続する。',
  },
  {
    title: '外部リンクは主要な関連要因ではなかった',
    description: '外部リンク数は本分野で有意な関連を示さなかった（β ≈ 0）。リンク数ではなく、主張と根拠の対応を執筆支援の原則とする。',
  },
]

const SYSTEM_STEPS = [
  {
    title: 'ブリーフを明示する',
    description: '対象読者、問題、目的、使用ツール、環境を本文生成前に整理する。',
  },
  {
    title: '構成案を確認する',
    description: '見出しの数を増やすのではなく、経験と判断の流れが読者に伝わる構造を確認する。',
  },
  {
    title: '根拠と適用条件を残す',
    description: 'モデル、バージョン、検証時点、失敗条件を明示し、断定できない主張を分ける。',
  },
  {
    title: '人が編集して完成させる',
    description: 'Markdown 下書きを書き手が確認し、声や経験を残したまま編集・再生成できる状態にする。',
  },
]

const FUTURE_PLANS = [
  'コード周辺の説明量、再現手順、バージョン表記など、完成済み分析に含まれない構造特徴を次の特徴設計として追加する。',
  'Qiita・9 タグ・2025 年以降という対象範囲を広げ、他の媒体・領域・期間への一般化を追加検証する。',
  'フォロワー数に代わる、著者の到達度を捉えるより適切な指標を検討する。',
  '執筆支援システムの有用性、制御感、負担、記事品質を対象とした評価設計を行い、検証を実施する。',
  '観察データに基づく関連分析であるという前提を維持し、因果的な「いいね最適化」に踏み込まない方針を今後の評価にも引き継ぐ。',
]

const REFERENCES = [
  {
    label: 'Qiita株式会社「Qiita、会員数150万人突破」',
    href: 'https://corp.qiita.com/releases/2025/04/one-million-five-hundred-thousand/',
  },
  {
    label: 'Qiita株式会社「個人開発×AI 記事トレンド」',
    href: 'https://corp.qiita.com/releases/2026/04/trend-announcement/',
  },
  {
    label: 'Stack Overflow 2025 Developer Survey: AI',
    href: 'https://survey.stackoverflow.co/2025/ai',
  },
  {
    label: 'Sarka & Ipsen — Knowledge sharing via social media in software development',
    href: 'https://doi.org/10.1057/s41275-017-0075-5',
  },
  {
    label: 'Hata et al. — GitHub Discussions: An exploratory study of early adoption',
    href: 'https://doi.org/10.1007/s10664-021-10058-6',
  },
  {
    label: 'Merchant et al. — Signals Matter: Understanding Popularity and Impact of Users on Stack Overflow',
    href: 'https://doi.org/10.1145/3308558.3313583',
  },
  {
    label: 'Figl et al. — The Influence of Code Comments on the Perceived Helpfulness of Stack Overflow Posts',
    href: 'https://doi.org/10.1007/s10664-025-10727-w',
  },
  {
    label: 'Mondal et al. — The Reproducibility of Programming-Related Issues in Stack Overflow Questions',
    href: 'https://arxiv.org/abs/2111.12204',
  },
  {
    label: 'Galappaththi et al. — Does This Apply to Me? Technical Context in Stack Overflow',
    href: 'https://arxiv.org/abs/2204.00110',
  },
  {
    label: 'Zhang et al. — An Empirical Study of Obsolete Answers on Stack Overflow',
    href: 'https://arxiv.org/abs/1903.12282',
  },
  {
    label: 'de Souza et al. — Generative AI for Technical Writing',
    href: 'https://aclanthology.org/2025.nodalida-1.67/',
  },
  {
    label: 'Sarker & Ifty — Automated and Context-Aware Code Documentation Leveraging Advanced LLMs',
    href: 'https://aclanthology.org/2025.inlg-main.29/',
  },
]

export function ResearchPage() {
  return (
    <main className="research-page">
      <MarketingNavigation currentPage="research" />
      <ResearchHero />
      <ScrollReveal>
        <ResearchBackgroundGoals />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchRelatedWork />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchPositioning />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchDesign />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchFindings />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchSystem />
      </ScrollReveal>
      <ScrollReveal>
        <ResearchPlans />
      </ScrollReveal>
      <ResearchClosing />
    </main>
  )
}

function ResearchHero() {
  return (
    <section className="research-hero">
      <div className="research-hero-copy">
        <h1>AIコーディング分野における<br />階層的重回帰を用いた要因分析と執筆支援システム</h1>
      </div>
    </section>
  )
}

function ResearchBackgroundGoals() {
  return (
    <ResearchSection number="02" title="背景・研究目的">
      <div className="research-prose is-strong">
        <p>
          AI コーディングや Vibe Coding に関する技術記事は増えています。しかし、実務への応用価値が高い記事が常に大きな反応を得るとは限らず、簡潔な記事が広く読まれる場合もあります。
        </p>
        <p>
          コミュニティ反応には記事内容だけでなく、著者の既存オーディエンス、公開条件、記事構成、視覚要素などが重なります。本研究はそれらを分けて捉え、AI コーディングという変化の速い領域で、どのような記事特徴が反応の差異と関連するかを検討します。
        </p>
      </div>
      <ol className="research-question-list">
        {RESEARCH_QUESTIONS.map((question, index) => (
          <li key={question}>
            <span>RQ {index + 1}</span>
            <p>{question}</p>
          </li>
        ))}
      </ol>
    </ResearchSection>
  )
}

function ResearchRelatedWork() {
  return (
    <ResearchSection number="03" title="関連研究">
      <p className="research-section-lead">
        隣接する研究は Q&amp;A や議論型プラットフォームを中心に蓄積されてきました。本研究と各研究領域との関係は次の通りです。
      </p>
      <div className="research-data-rows">
        {POSITIONING_CONTRASTS.map((contrast) => (
          <div key={contrast.label}>
            <span>{contrast.label}</span>
            <p>{contrast.value}</p>
          </div>
        ))}
      </div>
      <ol className="research-reference-list">
        {REFERENCES.map((reference) => (
          <li key={reference.href}>
            <a href={reference.href} target="_blank" rel="noreferrer">
              <span>{reference.label}</span>
              <ArrowUpRight size={14} />
            </a>
          </li>
        ))}
      </ol>
    </ResearchSection>
  )
}

function ResearchPositioning() {
  return (
    <ResearchSection number="04" title="研究の位置付け">
      <p className="research-section-lead">
        本研究は、対象・言語・領域の三つの条件が交差する、これまで検討されてこなかった位置に立ちます。
      </p>
      <div className="research-compare-table">
        <div className="research-compare-head">
          <span>観点</span>
          <span>既存研究</span>
          <span>本研究</span>
        </div>
        {POSITIONING_TABLE.map((row) => (
          <div key={row.dimension} className="research-compare-row">
            <span>{row.dimension}</span>
            <p>{row.prior}</p>
            <p className="is-ours">{row.ours}</p>
          </div>
        ))}
      </div>
      <p className="research-source-note">
        この位置付けは検索範囲内で確認された研究上の空白に基づくものであり、網羅的な不存在の証明ではありません。個別の文献は「関連研究」を参照してください。
      </p>
      <div className="research-contribution-grid">
        <article>
          <h3>領域を限定する</h3>
          <p>一般的な文章生成ではなく、日本語の AI コーディング記事という狭い垂直領域の共有行動を扱います。</p>
        </article>
        <article>
          <h3>外的要因と内容を分ける</h3>
          <p>著者の到達度を記事品質と混同せず、内容特徴が持つ追加的な説明力を検討します。</p>
        </article>
        <article>
          <h3>分析を執筆判断へつなぐ</h3>
          <p>数値をスコア化せず、書き手が読者、構成、根拠、適用条件を確認できるワークフローへ接続します。</p>
        </article>
      </div>
    </ResearchSection>
  )
}

function ResearchDesign() {
  return (
    <ResearchSection number="05" title="研究設計">
      <p className="research-section-lead">
        階層的重回帰を用い、著者側・公開条件の要因を先に投入した後で、記事内容特徴がどれだけ追加的に差異を説明するかを確認しました。
      </p>
      <div className="research-data-rows">
        {STUDY_ROWS.map((row) => (
          <div key={row.label}>
            <span>{row.label}</span>
            <p>{row.value}</p>
          </div>
        ))}
      </div>
      <p className="research-source-note">
        固定シード、事前に定めたフィルタ、外れ値除外・分位点回帰・ロジスティック回帰による頑健性確認を含みます。
      </p>
    </ResearchSection>
  )
}

function ResearchFindings() {
  return (
    <ResearchSection number="06" title="主な結果" tone="dark">
      <div className="research-result-highlight">
        <span>内容特徴の追加的説明力</span>
        <strong>ΔR² = 0.071</strong>
        <p>外的要因のみのモデルは R² = 0.207、内容特徴を加えると R² = 0.278。この差が統制後にも残る内容特徴の説明力であり、因果効果や予測精度ではありません。</p>
      </div>
      <div className="research-finding-list">
        {FINDINGS.map((finding) => (
          <article key={finding.title}>
            <h3>{finding.title}</h3>
            <p>{finding.description}</p>
          </article>
        ))}
      </div>
    </ResearchSection>
  )
}

function ResearchSystem() {
  return (
    <ResearchSection number="07" title="執筆支援システムへの接続">
      <p className="research-section-lead">
        研究結果を「こう書けば反応が増える」という指示に変換せず、説明可能で再利用しやすい記事を組み立てる編集支援として実装します。
      </p>
      <div className="research-system-steps">
        {SYSTEM_STEPS.map((step, index) => (
          <article key={step.title}>
            <span>{String(index + 1).padStart(2, '0')}</span>
            <div>
              <h3>{step.title}</h3>
              <p>{step.description}</p>
            </div>
          </article>
        ))}
      </div>
    </ResearchSection>
  )
}

function ResearchPlans() {
  return (
    <ResearchSection number="08" title="今後の予定">
      <ul className="research-limit-list">
        {FUTURE_PLANS.map((plan) => (
          <li key={plan}>{plan}</li>
        ))}
      </ul>
    </ResearchSection>
  )
}

function ResearchClosing() {
  return (
    <section className="research-closing">
      <h2>分析から、書き手が判断できる<br />執筆支援へ。</h2>
      <Link href="/workspace" className="home-primary-action">
        ワークスペースを見る
        <ArrowRight size={17} />
      </Link>
    </section>
  )
}

function ResearchSection({
  number,
  title,
  tone = 'light',
  children,
}: {
  number: string
  title: string
  tone?: 'light' | 'dark'
  children: React.ReactNode
}) {
  return (
    <section className={`research-section ${tone === 'dark' ? 'is-dark' : ''}`}>
      <header>
        <span>{number}</span>
        <h2>{title}</h2>
      </header>
      <div className="research-section-body">{children}</div>
    </section>
  )
}
