# Fallback — Global editorial fonts and English navigation

## Blast radius
Because typography is global, a bad font configuration can affect every route through build failure,
missing glyphs, fallback flashes, changed wrapping, clipped navigation, or slide overflow. Backend
behavior, generated Markdown data, authentication, and stored drafts are not changed.

## Detection
- Docker build fails while resolving either Google font.
- English or Japanese glyphs use an unintended fallback family.
- Generated Markdown retains the old monospaced editor or a different preview font.
- Navigation labels, destinations, active state, or language semantics are wrong.
- Any representative route gains blocking overflow, clipped controls, or unreadable text.

## Rollback procedure
1. Stop further rollout and identify the spec 040 edits in the five scoped frontend files.
2. Restore the prior root layout font state, global system-font tokens, Markdown editor class, and
   Japanese navigation labels; any discard, git restore, or revert requires its own explicit approval.
3. Rebuild and recreate the frontend container with Docker.
4. Re-run every criterion in `testing.md` against the restored typography and navigation.
5. If already deployed, roll back to the last known-good Vercel frontend deployment only after the
   user explicitly approves that external action.

## Verified
- [ ] Procedure actually executed or rehearsed at least once.
