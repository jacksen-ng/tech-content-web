# Testing — workflow-guided writing

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.
Tooling must run inside containers.

## Slice 1 — Shared workflow contracts
- [ ] Backend and frontend define matching workflow/stage/brief/proposal fields — verify via static read
  of `backend/api/schemas/chat.py` and `frontend/lib/types.ts`.
- [ ] Existing minimal chat requests remain accepted or have an explicit compatibility path — verify via
  containerized backend smoke script against the schema.
- [ ] Expanded proposal payload can represent content type, target readers, purpose, reader outcome,
  tools, problem, solution, code strategy, visual plan, and outline — verify via schema construction in
  the backend container.

## Slice 2 — Backend workflow router and brief loop
- [ ] Generate-new workflow asks no more than one missing brief question per assistant turn — verify with
  a mocked or low-cost provider scenario for incomplete briefs.
- [ ] Generate-new workflow proceeds to outline once minimum brief is complete — verify with a mocked or
  low-cost provider scenario.
- [ ] Guided workflows do not use the old "same topic 3 turns means propose" shortcut — verify by code
  inspection and a scenario with missing minimum fields.
- [ ] No assistant-visible response contains engagement scores or study numbers — verify with static
  prompt inspection and a sample response check.

## Slice 3 — Improve-existing backend path
- [ ] Pasted existing content is analyzed before rewrite — verify with an improve-existing scenario and
  event/output order.
- [ ] Missing reader / purpose / outcome triggers a targeted question before rewrite — verify with an
  incomplete improve-existing scenario.
- [ ] Rewrite generation requires user confirmation — verify with a scenario where analysis completes but
  no rewrite confirmation is sent.
- [ ] Compare output is qualitative and contains no numeric quality or engagement claims — verify with a
  sample compare event/output.

## Slice 4 — Generate-new backend path
- [ ] Rough topic/notes are extracted into ArticleBrief fields where possible — verify with a sample
  AI-coding topic.
- [ ] Outline generation happens before full Markdown generation — verify event/output order.
- [ ] Full Markdown generation requires explicit confirmation — verify no full article appears before the
  confirm stage.
- [ ] Generated article prompt receives the full available brief, not just topic / audience / angle /
  outline — verify by prompt-render inspection in the backend container.

## Slice 5 — Frontend workflow shell and guided intake
- [ ] First screen shows app name, short Japanese description, and two workflow actions — verify by
  browser screenshot through the running container.
- [ ] Improve-existing panel supports paste, analyze, answer missing question, and rewrite confirmation —
  verify manually in browser against a running backend or mocked stream.
- [ ] Generate-new panel supports topic input, guided questions, outline confirmation, and final article
  confirmation — verify manually in browser against a running backend or mocked stream.
- [ ] Proposal card renders the expanded brief without text overflow at desktop viewport sizes — verify
  by browser screenshot.

## Slice 6 — Editor actions and compare flow
- [ ] Markdown editor still supports edit and preview — verify manually in browser.
- [ ] Copy Markdown writes the current editor content to clipboard — verify manually in browser.
- [ ] Save draft stores to localStorage under the versioned key and survives reload — verify manually in
  browser devtools.
- [ ] Regenerate requires explicit feedback before sending a request — verify manually in browser.
- [ ] Improve-existing compare view lets the user apply revised content into the editor or keep editing
  manually — verify manually in browser.

## Build / lint / smoke
- [ ] Frontend image builds in the deploy environment — verify via `docker compose build frontend`.
- [ ] Backend image builds in the deploy environment — verify via `docker compose build backend`.
- [ ] Frontend lint does not add new issues beyond documented pre-existing lint debt — verify inside the
  Docker builder/runtime used for frontend linting and record exact counts.
- [ ] Backend import/schema smoke succeeds inside the backend container. If using a heredoc script with
  `docker run`, pass `-i` per L-003.
