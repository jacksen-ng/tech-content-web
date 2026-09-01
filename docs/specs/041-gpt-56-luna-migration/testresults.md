# Test Results — GPT-5.6 Luna migration

- **Spec:** 041-gpt-56-luna-migration
- **Run date:** 2026-09-01
- **Result:** passed

## Per criterion

| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| Backend settings and provider defaults | Backend-container assertions | pass | Both resolved to `gpt-5.6-luna`; `STATIC_CONFIG_OK` |
| Example environment | Backend-container read-only assertion | pass | Exactly one `OPENAI_MODEL=gpt-5.6-luna` line |
| Picker label and active old-model references | Backend-container assertion plus scoped search | pass | Exact Luna label present; `ACTIVE_OLD_MODEL_REFS=none` |
| Local key model access | OpenAI Models API with sanitized output | pass | Returned model id `gpt-5.6-luna` |
| Vercel Production variable names | `vercel env ls production` | pass | `OPENAI_API_KEY` and `OPENAI_MODEL` listed as Encrypted |
| Production variables work behaviorally | Authenticated production chat | pass | The signed-in workspace completed a Luna brief-suggestion turn without a provider error |
| Live provider compatibility | Real provider calls inside backend container | pass | Text, stream, function tool, tool-result replay, and structured JSON probes all completed; tool calls used the user-approved `reasoning_effort=none` compatibility path |
| Existing backend checks | Three dependency-free test modules in backend container | pass | 4 OpenAI-provider, 6 tool-facts, and 12 guided-step checks passed |
| Frontend production build | `docker compose build frontend` | pass | Next.js production build compiled and generated all routes |
| Local runtime smoke | Recreated Docker services plus HTTP/browser checks | pass | `/health` and `/workspace` returned 200; unauthenticated `/workspace` redirected to the expected login route |
| Vercel deployments reach Ready | Vercel deployment inspection and full build-log review | pass | Backend deployment `dpl_7cW2gVAjk4TEQmnPXxKHNcneTTvq` and frontend deployment `dpl_Eg9c9u47R2se33DEoXBxgLP2Pfm4` reached Ready from commit `ebf6879` |
| Production label and chat | Authenticated Chrome smoke | pass | `OpenAI GPT-5.6 Luna` rendered and a Codex CLI topic produced populated brief candidates |
| Secret hygiene | Containerized scan excluding `.env` | pass | `TRACKED_SECRET_SCAN_OK`; no key value emitted |
| Formal review gates | Current tool-surface inspection | unavailable | `/code-review` and `/security-review` are not callable; focused parameter, build, runtime, and secret checks were run instead |

## Compatibility findings and resolution

- Attempt 1: the existing provider sent deprecated `max_tokens`; Luna requires
  `max_completion_tokens`. The provider translation was corrected.
- Attempt 2: the existing provider sent caller temperatures `0.7`/`0.0`; Luna accepts only the
  default temperature. GPT-5.6 calls were changed to omit that field.
- Attempt 3: text and streaming passed, then function calling failed because Luna does not support
  function tools with default reasoning on Chat Completions. OpenAI's error requires Responses API
  or `reasoning_effort=none`.
- The user selected the minimal Chat Completions path. GPT-5.6 function-tool requests now send
  `reasoning_effort=none`; tool-free requests retain the model default. A resumed live probe passed
  text, streaming, function tools, tool-result replay, and structured JSON.
- Commit `ebf6879` was pushed to `main`; both Git-integrated Vercel deployments reached Ready.
- Production `/health` returned status `ok`, `/workspace` returned HTTP 200, the Luna label rendered,
  and an authenticated brief-suggestion turn completed successfully.

## Residual observations

- The frontend Vercel build retained pre-existing warnings about mismatched tracing roots and two
  dependency install scripts awaiting explicit allow-list review. No dependency changed in this
  migration, the build completed successfully, and these warnings were not introduced by spec 041.
- The formal `/code-review` and `/security-review` gates remain unavailable in the current tool
  surface; their focused local substitutes are recorded above.
