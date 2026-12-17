# qiita-ai-coding-analysis

Variance decomposition of Qiita "likes" (LGTM) counts in the AI-coding /
vibe-coding niche, replicating a professor's hierarchical multiple regression
framework so the two sets of results are directly comparable.

The goal is **variance decomposition, not prediction.** The statistical model
is fixed to a linear hierarchical regression (`statsmodels`); no tree ensembles
or neural nets are used, because the contribution of this work is comparability
with the professor's baseline, not predictive accuracy.

## Baseline to replicate (professor's result on 1,000 Qiita `python` articles, 2025)

| Metric | Baseline |
|---|---|
| Block 1 R² (external factors only) | 0.029 |
| Block 2 R² (+ content features) | 0.110 |
| ΔR² (content contribution) | +0.081, partial F(8,987)=11.3, p≈2e-15 |
| Unexplained | ~89% |
| Quantile reg.: external-link β | median 0.10 / upper 0.52 |
| Logistic (0 vs ≥1 like) | headings +0.34, code blocks −0.29, tags +0.25, followers +0.18 |

## Corpus definition (construct validity)

**Tier-1 tag set (9 tags):** `ClaudeCode, Cursor, GitHubCopilot, vibecoding,
Cline, GeminiCLI, Devin, Windsurf, AIコーディング`. Window: `created_at >=
2025-01-01`. Articles are deduplicated by item `id` (a multi-tag article counts
once) while keeping the full tag list.

**Deliberately excluded tags, and why:**

- `生成AI, LLM, AIエージェント, プロンプトエンジニアリング, Claude` — too broad;
  many articles are unrelated to coding practice and would dilute the
  "AI-coding article" construct.
- `copilot` (lowercase) — mixes in Microsoft 365 Copilot (non-coding) articles.
- `Codex` — risk of contamination from 2021-era OpenAI Codex articles. Held out
  for now; only added (with `created_at >= 2025-01-01`) if the Tier-1 deduped
  corpus falls short of 1,000 articles.

This corpus is deliberately narrow: every tag names a tool that appeared from
mid-2024 onward, so article age is naturally compressed and exposure-time
confounding is more homogeneous than in the professor's full `python` corpus.

## Hard constraints

1. Runs entirely **locally** in Docker — no cloud deploy, CI/CD, or services.
2. Each phase **stops for confirmation** before the next begins.
3. **No early-spread / initial-diffusion variables** as predictors (mediator
   problem). `created_at` and `fetched_at` are retained for a possible future
   snapshot-based mediation analysis.
4. Statistical model **fixed to `statsmodels`** linear hierarchical regression.
5. **No sample selection on the dependent variable** (`likes_count`).
6. Reproducible: all randomness uses a fixed, logged seed; filtering rules are
   fixed before analysis and never changed after seeing results.

## Data filtering (fixed before analysis)

Articles with body Markdown length < 100 characters are dropped (promo /
placeholder posts). The dropped count is logged.

## Layout

```
qiita-ai-coding-analysis/
├── data/
│   ├── raw/articles.jsonl    # raw collection, append-only, local only (gitignored)
│   └── features.csv          # numeric feature table, local only (gitignored)
├── scripts/
│   ├── phase0_corpus_check.py
│   ├── collect.py            # Phase 1
│   └── features.py           # Phase 2
├── analysis/main.ipynb       # Phase 3 (statsmodels)
├── reports/results.md        # Phase 4
├── requirements.txt
└── README.md
```

## Running (Docker, from this directory)

The project root is bind-mounted to `/app`; all paths in code are relative to
it, so data persists on the host. The token is passed via `--env-file .env`
(the `.env` is gitignored and holds `QIITA_TOKEN`).

```bash
docker run --rm \
  -v "$(pwd)":/app -w /app \
  --env-file .env \
  python:3.12-slim \
  python scripts/phase0_corpus_check.py
```

Or via Compose: `docker compose run --rm analysis`.

## Follower count sensitivity analysis

Run this comparison from `qiita-ai-coding-analysis/` with the dependencies in
`requirements.txt` and the original local `data/features.csv`.

```bash
python analysis/sensitivity_analysis.py --input data/features.csv --output reports/follower_sensitivity.json
```

Omit `--output` to print the JSON to stdout. The committed
[aggregate results](reports/follower_sensitivity.json) use the 1,000 articles
collected on 2026-06-07 (JST). A new API request may return different values.
Keep the raw responses, article IDs and feature rows local.

The script fits Model 2 twice on the same articles. The second fit omits only
the standardized log follower count. Both fits use log(1 + likes) as the
outcome, log body length, sample standard deviations for scaling, and
indicator variables for posting hour band and weekday (morning and Monday
as references). The report includes article-weighted follower counts,
R², continuous coefficients, conventional OLS 95% t intervals and two-sided
p-values. Intervals do not account for clustering by author.

The follower count came from the author profile at collection. The comparison
checks whether the estimated associations depend on including that snapshot.
It cannot identify the direction of causation between likes and followers.
