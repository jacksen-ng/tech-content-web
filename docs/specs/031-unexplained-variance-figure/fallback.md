# Fallback — Unexplained-variance hypothesis figure + /slide page

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius

A hypothesis figure that reads as a quantitative decomposition would fabricate research
claims on thesis-facing surfaces (report, PPT, public deck). No backend/data/deploy
surface is touched.

## Detection

- Visual Read finds digits, ranked sizing, or missing 仮説 labeling in the boxes.
- Cross-read finds figure wording diverging from `results.md` / the slide.
- Frontend container build fails or `/slide` renders broken after the page.tsx edit.

## Rollback procedure

1. Frontend: revert the `page.tsx` slide entry/renderer via git checkout/revert — git
   action, per-action approval.
2. results.md: revert the added paragraph via git checkout/revert — git action,
   per-action approval.
3. Artifacts: remove `fig_unexplained_map.png` / `_slide.png` and
   `scripts/plot_unexplained_map.py` — deletes, each per-action approval.
4. Re-verify: `docker compose up -d --build frontend` shows the 11-page deck;
   `ls reports/figures/` shows only pre-031 artifacts.

## Verified

- [ ] procedure actually executed or rehearsed at least once
