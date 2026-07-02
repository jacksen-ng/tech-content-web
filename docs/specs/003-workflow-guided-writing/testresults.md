# Test results — workflow-guided writing

Run date: 2026-07-01.

## Container builds
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Backend image builds in deploy environment | `docker compose build backend` | **PASS** | image `tech-content-web-backend` built successfully |
| Frontend image builds in deploy environment | `docker compose build frontend` | **PASS** | Next build completed; routes `/`, `/library`, `/style-guide` generated |
| Backend health endpoint remains available | `docker compose up -d --build backend` then `curl http://localhost:8000/health` | **PASS** | returned `{"status":"ok"}` |
| Frontend serves from built image | `docker run --rm -d --name tcw-frontend-check -p 3107:3000 -e NEXT_PUBLIC_API_URL=http://host.docker.internal:8000 tech-content-web-frontend` | **PASS** | `curl -I http://localhost:3107` returned `200` |

## Backend workflow smoke
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Minimal legacy request remains accepted | backend container schema smoke with `ChatRequest(message='x')` | **PASS** | request parsed with `workflow=None` |
| Expanded workflow request parses | backend container schema smoke with `workflow='generate_new'`, `stage='outline'`, and `ArticleBrief` | **PASS** | request parsed and preserved topic |
| Generate-new missing brief loop asks one question | SSE request with only topic notes | **PASS** | streamed one targeted Japanese question asking for article type, then `done` |
| Generate-new complete brief proceeds to outline/proposal | SSE request with minimum complete brief | **PASS** | streamed support text, outline, and `propose` event with `workflow='generate_new'`, `stage='draft'`, and expanded `article_brief` |
| Improve-existing analyzes before rewrite | SSE request with pasted content and complete brief | **PASS** | streamed qualitative analysis and a `propose` event with `workflow='improve_existing'`, `stage='rewrite'`; no rewrite generated before confirmation |

## Frontend smoke
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| First screen shows the two workflow actions | `curl http://localhost:3107` against built frontend container | **PASS** | found `既存の記事を改善` and `新しく記事を作る`; the global navbar remains the brand surface |
| Editor actions are wired in code | static read of `frontend/app/page.tsx`, `OutputColumn.tsx`, and `OutputEditor.tsx` | **PASS** | copy uses clipboard, local save writes `tech_content_drafts_v1`, regenerate requires explicit feedback |
| Compare flow is available for improve-existing | static read of `OutputEditor.tsx` and `page.tsx` | **PASS** | original content is passed to compare view only for `improve_existing` workflow |

## Safety and thesis guardrails
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| No visible engagement prediction surface | `rg -n "engagement score|predicted likes|R²|p-value|β|係数|予測値|いいね" backend/agents backend/api frontend/app frontend/components frontend/hooks frontend/lib -S` | **PASS** | no runtime-code matches |
| Pasted content is not logged in the new workflow path | static read of `backend/agents/main_agent.py` and `backend/agents/workflow.py` | **PASS** | pasted content is used for analysis/rewrite context but not logged |
| No new dependency introduced | static read of package files and implementation | **PASS** | no package manifests changed |

## Lint
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Frontend lint does not add new issues beyond documented debt | `docker build --target builder -t tcw-frontend-builder ./frontend` then `docker run --rm tcw-frontend-builder npm run lint` | **PARTIAL — pre-existing only** | lint reports 7 problems (5 errors, 2 warnings), matching the documented pre-existing count from spec 002: `react-hooks/set-state-in-effect` in `page.tsx`, `OnboardingModal.tsx`, `OutputEditor.tsx`, `useUserProfile.ts`, plus unused `_props` warnings in critique components |

## Not fully exercised
- Full browser click-through with screenshots was not completed in this pass; HTTP/container smoke verified the first screen, and backend SSE smoke verified workflow behavior.
- Dedicated `/code-review` and `/security-review` commands were not available as callable tools in this session; the safety gate used targeted static scans and manual code inspection instead.

## Follow-up UI correction — 2026-07-01
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| `記事タイプ` options are Japanese | open `http://localhost:3107/` in an in-app browser verification tab, click `新しく記事を作る`, inspect DOM snapshot | **PASS** | options rendered as `チュートリアル`, `技術ブログ`, `トラブルシュート`, `学習メモ`, `プロジェクト紹介`, `比較記事` |
| `コード方針` options are Japanese | same in-app browser DOM snapshot | **PASS** | options rendered as `コードなし`, `短いコード例`, `実行できるサンプル`, `Before / After の差分` |
| `図解方針` options are Japanese | same in-app browser DOM snapshot | **PASS** | options rendered as `図解なし`, `スクリーンショット`, `概念図`, `ワークフロー図` |
| Model pill is specific | HTTP smoke and in-app browser DOM snapshot | **PASS** | rendered `OpenAI GPT-4o`, matching backend default `OPENAI_MODEL=gpt-4o` |
| Icon implementation uses existing dependency | static read of `frontend/package.json` and `WorkflowPanel.tsx` | **PASS** | project already depends on `lucide-react`; no `react-icons` package or manifest change was added |
| Frontend image still builds | `docker compose build frontend` | **PASS** | Next build and TypeScript completed |
| Frontend lint did not gain new issues | `docker build --target builder -t tcw-frontend-builder ./frontend` then `docker run --rm tcw-frontend-builder npm run lint` | **PARTIAL — pre-existing only** | after fixing a transient `Image` icon alias warning, lint returned to the documented 7 problems: 5 pre-existing errors and 2 pre-existing warnings |

## Follow-up UI cleanup — 2026-07-01
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Repeated left-panel product header is removed | HTTP smoke and in-app browser verification on `http://localhost:3107/` | **PASS** | `Tech Content Web` and `AI コーディング記事を、構成から下書きまで整えるワークスペース。` are absent from the left panel |
| Workflow heading subtitles are removed | in-app browser verification tab, click `新しく記事を作る`, inspect DOM state | **PASS** | `必要な情報だけ確認して、構成案から記事生成へ進みます。` is absent after workflow selection |
| Guided field labels are visually stronger | in-app browser DOM inspection after clicking `新しく記事を作る` | **PASS** | `トピック` label class includes `font-semibold text-ink-text` |
| Frontend image still builds | `docker compose build frontend` | **PASS** | Next build and TypeScript completed |
| Frontend lint did not gain new issues | `docker build --target builder -t tcw-frontend-builder ./frontend` then `docker run --rm tcw-frontend-builder npm run lint` | **PARTIAL — pre-existing only** | lint remains the documented 7 problems: 5 pre-existing errors and 2 pre-existing warnings |
