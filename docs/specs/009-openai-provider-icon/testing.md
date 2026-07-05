# Testing — OpenAI provider icon

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Dependency and icon swap
- [x] `react-icons@5.7.0` is present in the frontend manifest and lockfile — verify via `docker run --rm -v "$PWD/frontend:/src:ro" -w /tmp node:22-alpine sh -c 'cp /src/package.json /src/package-lock.json . && npm ci --ignore-scripts >/dev/null && npm ls react-icons --depth=0'`.
- [x] `WorkflowPanel` uses `BsOpenai` and no longer uses `Bot` for the model button — verify via `rg -n "BsOpenai|\\bBot\\b|react-icons/bs" frontend/components/workflow/WorkflowPanel.tsx`.
- [x] Frontend Docker build passes — verify via `docker compose build frontend`.
- [x] New dependency has no known npm audit findings attributable to `react-icons`; existing `next`/`postcss` advisories are recorded separately — verify via `docker run --rm -v "$PWD/frontend:/src:ro" -w /tmp node:22-alpine sh -c 'cp /src/package.json /src/package-lock.json . && npm ci --ignore-scripts >/dev/null && npm audit --omit=dev --json > audit.json || true; node -e "const fs=require(\"fs\"); const a=JSON.parse(fs.readFileSync(\"audit.json\",\"utf8\")); const keys=Object.keys(a.vulnerabilities||{}); if (keys.includes(\"react-icons\")) process.exit(1); console.log(JSON.stringify({vulnerabilities: keys, reactIconsAffected: false, total: a.metadata?.vulnerabilities?.total ?? 0}));"'`.
- [x] Browser smoke check confirms the model button still displays `OpenAI GPT-5.4 nano` and contains a non-lucide OpenAI SVG icon — verify at the local frontend URL after recreating or starting the frontend container.
