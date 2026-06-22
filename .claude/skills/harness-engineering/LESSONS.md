# LESSONS — tech-content-web

Self-maintained by the harness (Phase 0 reads, Phase 9 writes). Keep entries terse; the
`rule:` line is what Phase 0 applies — imperative and checkable.

**Hygiene (applied at every Phase 9):**
- Same root cause → bump `hits` on the existing entry; never duplicate.
- `hits ≥ 2` → propose promotion (Tier 1) to a CLAUDE.md red line or a hook → `status: promoted`.
- Cap: 30 `active` entries. At the cap, mark the oldest non-recurring entry `status: expired`
  (kept in the file; physically deleting lines is a delete → user approval).
- `status: stale` = contradicted by live code (set during Phase 0/4); verify, then fix or expire.

No lessons recorded yet. Phase 9 appends entries below using this format:

---

## L-001 — <imperative title, e.g. "Check pagination is 1-indexed in the X API">
- status: active            <!-- active | promoted | stale | expired -->
- hits: 1                   <!-- times this recurred or prevented a repeat -->
- dates: <YYYY-MM-DD>
- surface: tcw-<surface>    <!-- routing-table surface; Phase-0 recall filters on this -->
- symptom: <what was observed, one line>
- root cause: <why it actually happened, one line>
- rule: <the prevention rule Phase 0 should apply — one line, imperative>
