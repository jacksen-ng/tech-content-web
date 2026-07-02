# Test Results — brief-assist UI

- **Spec:** 004-brief-assist-ui
- **Run date:** 2026-07-01
- **Result:** implemented; frontend lint remains partial due to documented pre-existing debt

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| Shared stage types include `brief_suggest` | static read of `backend/api/schemas/chat.py` and `frontend/lib/types.ts` | pass | backend and frontend stage unions include `brief_suggest`; frontend SSE union includes `brief_suggestions` |
| Legacy and guided schema requests still parse | `docker run --rm -i tech-content-web-backend python - <<'PY' ...` | pass | parsed `workflow='generate_new'`, `stage='brief_suggest'`, and existing `ArticleBrief` |
| `reader_outcome` remains in contract while hidden in UI | backend schema smoke and browser DOM check | pass | backend accepts/infer `reader_outcome`; browser DOM does not show `読後にできること` |
| Backend returns structured suggestions without full article generation | `curl -sN -X POST http://localhost:8000/chat/stream` with `stage='brief_suggest'` | pass | returned `brief_suggestions`, a short assistant token, and `done`; no `propose` or draft article |
| Suggestions include topic / purpose / problem / solution / reader outcome | Docker SSE smoke with Claude Code hooks fragment | pass | response included `topics`, `purposes`, `problems`, `solutions`, `tools_used`, and `article_brief.reader_outcome` |
| No visible engagement prediction surface | `rg -n "engagement score|predicted likes|R²|p-value|β|係数|予測値|いいね|quality score" ...` | pass | only match was the backend prompt rule forbidding those outputs |
| Full user fragments are not logged | static read of `backend/agents/main_agent.py` and `backend/agents/workflow.py` | pass | fragment text is passed to provider and session, but no new log statement records full fragments |
| Generate panel shows two start modes | in-app browser on `http://localhost:3107/` | pass | DOM contained `アイデアがある` and `断片メモから作る` |
| Topic is candidate/custom selection | in-app browser DOM after selecting generate workflow | pass | `トピック` field showed candidate chips after suggestion plus a custom input; no separate duplicate topic textarea |
| `読後にできること` is absent from form | in-app browser DOM after suggestion and outline flow | pass | DOM state did not contain `読後にできること` |
| Audience and tools expose options plus custom input | in-app browser DOM | pass | audience chips included static and generated options; tools chips included `Claude Code`, `Cursor`, etc., with custom input |
| Suggest button renders GPT candidates | in-app browser with running backend | pass | `ブリーフ候補を作る` produced topic, purpose, problem, solution, reader, and tool candidates |
| Candidate click updates brief field | in-app browser | pass | clicking `設定ファイルの修正でhookを動かす方法` updated the topic input value |
| Outline still requires confirmation before full article | in-app browser | pass | `構成案を作る` produced outline text and `完成記事を生成しますか？` proposal, not a draft article |
| Local 3107 frontend can call backend | CORS preflight curl | pass | `access-control-allow-origin: http://localhost:3107` |
| Frontend image builds | `docker compose build frontend` | pass | Next build and TypeScript completed |
| Backend image builds | `docker compose build backend` | pass | backend image built successfully |
| Frontend lint count | `docker build --target builder -t tcw-frontend-builder ./frontend && docker run --rm tcw-frontend-builder npm run lint` | partial | 7 problems: 5 pre-existing `react-hooks/set-state-in-effect` errors and 2 pre-existing `_props` warnings |
| Backend smoke | backend container heredoc script with `-i` | pass | schema, fallback suggestions, JSON parse, and reader outcome inference returned expected output |

## Failures & follow-up
- Browser dynamic test initially failed with `Failed to fetch` because the local verification frontend is served from `http://localhost:3107`, while backend CORS only allowed `http://localhost:3000`. Fixed by adding `http://localhost:3107` to the explicit local CORS allow-list and verifying preflight.
- No `/code-review` or `/security-review` callable command was available in this session; quality/security gate used Docker build/lint/smoke, targeted static scans, CORS preflight, and manual code inspection.

