# Testing — workflow progress UI

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Message visibility model
- [x] Brief suggestion action does not leave a normal assistant chat bubble under the form — verify via browser scenario against the running frontend.
- [x] Outline action still retains the proposal payload, accept / decline status, sources, and provider switch metadata — verify via component state behavior and browser scenario.
- [x] No backend schema or frontend request contract changes are required — verify via static diff review.

## Slice 2 — Workflow result rendering
- [x] While brief suggestion is running, the left panel shows `AI がブリーフ候補を作成中…` and no implementation wording — verify via browser scenario.
- [x] After brief suggestions complete, useful suggestions appear in form fields/chips rather than in a chat bubble — verify via browser scenario.
- [x] Outline/analyze results render as compact workflow cards with accept / decline when a proposal exists — verify via browser scenario or mocked state if the backend cannot be run.

## Slice 3 — Regression checks
- [x] Frontend build/lint tooling runs inside Docker, not on the host — verify via Docker command output.
- [x] The running app is recreated after build before visual verification — verify via `docker compose up -d --build <service>` output.
- [x] No dependency manifest or lockfile changed — verify via static diff review.
