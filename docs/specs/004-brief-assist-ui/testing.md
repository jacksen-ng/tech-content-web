# Testing — brief-assist UI

Phase 6 runs this file top to bottom. Tooling must run inside containers.

## Slice 1 — Shared brief suggestion contract
- [x] Frontend/backend workflow stage types include the brief suggestion path — verify by static read of
  `backend/api/schemas/chat.py` and `frontend/lib/types.ts`.
- [x] Legacy chat and existing guided workflow requests still parse — verify with backend container
  schema smoke scripts.
- [x] `ArticleBrief.reader_outcome` remains accepted even though the UI hides the field — verify with
  backend schema smoke.

## Slice 2 — Backend brief suggestion path
- [x] `generate_new + brief_suggest` returns structured candidate data without generating a full article
  — verify with a Docker SSE smoke request.
- [x] Suggestions include topic / purpose / problem / solution and may infer reader outcome — verify with
  a rough-fragments sample.
- [x] Suggestion output contains no engagement scores, predicted likes, coefficients, p-values, or R² —
  verify with static prompt inspection and sample response scan.
- [x] Full user fragments are not logged by the new path — verify by code inspection.

## Slice 3 — Generate-new UI restructure
- [x] Generate panel shows `アイデアがある` and `断片メモから作る` start modes — verify in the in-app
  browser after recreating the frontend container.
- [x] `トピック` appears as candidate/custom selection, not a duplicated free input below the top textarea
  — verify in the in-app browser DOM snapshot.
- [x] `読後にできること` is absent from the form — verify in the in-app browser DOM snapshot.
- [x] `想定読者` and `使ったツール` expose selectable options plus custom input — verify in the in-app
  browser DOM snapshot.

## Slice 4 — Suggestion application
- [x] Clicking `ブリーフ候補を作る` requests GPT suggestions and renders selectable candidates — verify
  with a local running backend or controlled SSE sample.
- [x] Clicking a candidate updates `ArticleBrief` but suggestions do not overwrite manual input
  automatically — verify manually in browser.
- [x] `構成案を作る` sends inferred/selected brief fields, including hidden `reader_outcome` when present
  — verify by request inspection or backend smoke.

## Build / lint / smoke
- [x] Frontend image builds in the deploy environment — verify via `docker compose build frontend`.
- [x] Backend image builds in the deploy environment — verify via `docker compose build backend`.
- [x] Frontend lint does not add new issues beyond documented pre-existing lint debt — verify inside the
  Docker builder/runtime used for frontend linting and record exact counts.
- [x] Backend import/schema smoke succeeds inside the backend container. If using a heredoc script with
  `docker run`, pass `-i` per L-003.
