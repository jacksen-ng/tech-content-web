# Fallback — Practice-information elicitation and no-fabrication guard

- **Status:** implemented (2026-10-02; browser checks T8-T9 waived)
- **Spec:** 044-practice-info-no-fabrication

## Blast radius
- Affected: the `generate_new` flow on `/workspace` (brief form, outline, generated article).
- Not affected: sign-in, chat mode, the `improve_existing` flow, public pages, the crawler, R2 and
  Redis data. No data migration; the new fields exist only in request payloads.
- Worst realistic failures: the follow-up block traps the author (outline cannot be generated); the
  guard makes articles omit author-supplied details; the model still invents versions or results.

## Detection signals
- Before release: T6 or T7 fails, or T9 shows a blocked or leaking path.
- After release: the author cannot get past 構成案を作成; generated articles lack the 確認方法 section;
  `/chat/stream` returns 422 for `generate_new` requests (schema mismatch between frontend and
  backend deploys); Vercel function logs show prompt-format errors in `content_agent`.

## Rollback procedure
1. Fastest: in the Vercel dashboard, promote the previous production deployment of
   `tech-content-frontend` and `tech-content-backend` (instant rollback, no Git action).
2. Durable: revert the spec 044 commit(s) on `main` and push, which redeploys both projects through
   the Git integration. Reverting and pushing are Git actions and need the user's approval.
3. Partial: if only the frontend follow-up misbehaves, roll back the frontend alone. The backend
   change is additive and safe with the old frontend, which simply never sends the new fields.

## Ordering note
Deploy the backend before or together with the frontend. A new frontend talking to an old backend
loses the five fields silently (Pydantic ignores unknown keys), which is safe but makes the guard
look ineffective; verify the backend deployment first.

## Experiment safeguard
If the guard is rolled back during November, articles already generated for study 2 are unaffected
because they are saved text. Do not generate new condition-3 articles until the guard is restored,
or record which articles were produced without it.
