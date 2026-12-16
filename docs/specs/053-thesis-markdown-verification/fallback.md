# Fallback — 053

- Before release: drop the branch; main is unchanged.
- After release: revert the merge commit on main and push; Vercel redeploys the previous build.
  The change is prompt + post-processing + one frontend dependency; no data migration.
- Signals: articles losing content, repeated retries in logs (`content_agent shape retry`),
  preview layout breaks on tables.
