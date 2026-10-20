# Fallback — Concise, key-message-first articles in the new-article flow

Written before implementation. Executed (with per-action approvals) on a circuit-breaker trip or a
post-ship failure.

## Blast radius
- `generate_new` on `/workspace`: brief suggestions, outlines and generated articles. A bad prompt
  yields articles that are too short, lose substance, or drop the 確認方法 section for procedural
  topics.
- A schema mistake in `BRIEF_SUGGESTION_SCHEMA` makes the suggestion call fail; the existing static
  fallback (`fallback_brief_suggestions`) still answers, so the flow degrades rather than breaks.
- Chat mode, `improve_existing`, sign-in and the public pages are not touched.

## Detection
- testing.md T8/T9a fail (length, structure, notice).
- After deploy: the brief suggestion returns no chips at all (static fallback path) or the outline
  card shows the static 改善ポイント text for every request; backend logs show
  `brief suggestion` / `outline/support LLM failed` warnings.
- The author's own read of a generated article finds it thinner than the plain-GPT version.

## Rollback procedure
1. Before push: discard nothing automatically; report the failing criterion and the attempts (circuit
   breaker: 3 cycles per slice).
2. After push: `git revert <spec 048 code commit>` on `main` and push (each a Git action needing the
   user's approval); the Vercel Git integration redeploys both projects. The doc commit can stay.
3. Faster alternative if the revert is not approved yet: in the Vercel dashboard, promote the
   previous production deployment of `tech-content-backend` (and `tech-content-frontend` if slice 4
   is at fault) — the user runs this step (L-038).
4. No data reversal is needed: briefs are request payloads and nothing is persisted.

## Verified
- [ ] procedure actually executed or rehearsed at least once (not needed: no post-ship failure; the revert range is the single commit b60b63a)
