# Testing — 021-research-positioning-section

- **Status:** implemented
- **Spec:** 021-research-positioning-section

## Slice 1 — local (containerized, per L-001/L-002)
1. Container build passes — `docker compose up -d --build frontend`; expect clean build, service up.
2. Section renders with approved copy and placement — browser on `localhost:3000/research`
   (hard refresh): 研究の位置付け appears at the approved position; lead, three-condition grid,
   four contrast rows, and source note all visible after scroll reveal.
3. Numbering sequential — visually confirm sections read 01–09 in order, no duplicate/gap.
4. Number-free check — the new section's rendered text contains no numerals presented as
   findings (grep the added JSX copy for digits; RQ labels and section numbers excluded).
5. Tracked-files check (L-005) — `git status` lists the modified ResearchPage.tsx; no new
   untracked-but-needed files.

## Slice 1 — deployed (after approved push + CI)
6. Deploy workflow green for the commit.
7. Production `/research` shows the new section identically (browser check on the Cloud Run URL).
