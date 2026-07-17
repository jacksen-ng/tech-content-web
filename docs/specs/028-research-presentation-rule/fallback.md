# Fallback — Record the settled research-presentation rule

## Blast radius

Future agents could use the wrong research title or generate decks with the wrong page count if the
instruction is inaccurate. Runtime application behavior is unaffected.

## Detection

- The exact title does not match `/research`.
- The rule allows more or fewer than eight pages or excludes the title page.
- A long one-time prompt bloats the always-on AGENTS context.

## Rollback procedure

1. Stop before committing or pushing.
2. Restore the previous `AGENTS.md` paragraph with a scoped patch.
3. Re-run the focused documentation checks.
4. If a later Git revert is requested, obtain explicit per-action approval before executing it.

## Verified

- [ ] Procedure actually executed or rehearsed at least once.
