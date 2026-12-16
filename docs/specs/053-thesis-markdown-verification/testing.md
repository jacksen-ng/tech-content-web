# Testing — 053

- T1 prompt rules (unit, tests.test_verification_section).
- T2 static outline counts verification inside three.
- T3 heading normalization (renames only headings naming 確認方法, ignores code fences).
- T4 Case A: method given; retry fixes heading; fallback inserts brief method verbatim.
- T5 Case B: no method; unverified-notice section.
- T6 Case C: conceptual article untouched, no retry.
- T7 Case D: table passes through unchanged.
- T8 Case E: more than three points triggers retry; never deletes; notice.
- T9 over-length notice; no topic literals; notices reach main agent.
- T10 regression: all existing backend test modules.
- T11 frontend: eslint (no new findings vs main), tsc, `next build`, server render of a GFM table.
- T12 live: original topic and Cases A-E on the deployed site after merge (needs sign-in).
