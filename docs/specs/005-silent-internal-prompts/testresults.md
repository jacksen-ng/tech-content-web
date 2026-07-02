# Test Results — silent internal prompts

- **Spec:** 005-silent-internal-prompts
- **Run date:** 2026-07-02
- **Result:** implemented; frontend build passed; lint remains partial due to known pre-existing issues

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| Silent send option does not append a user message | source read and in-app browser on `http://localhost:3107` | pass | `showUserMessage: false` skips user bubble append; browser brief flow had no `ブリーフ候補を作ってください。` and no user bubble |
| Default send behavior can still append user messages | source read of `useChatStream.send` | pass | `options.showUserMessage ?? true` preserves default behavior |
| Assistant placeholder still receives tokens | in-app browser brief and outline flows | pass | assistant message streamed confirmation / outline while user prompt stayed hidden |
| Action loading label clears on success/error | source read plus browser brief completion | pass | `setActionLabel(null)` runs on stream completion/error; brief loading disappeared after completion |
| `ブリーフ候補を作る` sends silently | in-app browser | pass | no visible `ブリーフ候補を作ってください。`; candidates rendered |
| `ブリーフ候補を作る` loading label | in-app browser during request | pass | DOM contained `AI がブリーフ候補を作成中…` and no failed fetch |
| `構成案を作る` sends silently | in-app browser | pass | no visible `記事の構成案を作ってください。`; no `あなた` user bubble; proposal card rendered |
| `構成案を作る` loading label | source read | pass | `handleGenerateOutline` passes `LOADING_OUTLINE`; response completed too quickly to capture intermediate browser state |
| `分析する` sends silently | in-app browser | pass | no visible `貼り付けた内容を分析して...`; no user bubble; assistant analysis rendered |
| `分析する` loading label | source read | pass | `handleAnalyzeExisting` passes `LOADING_ANALYZE`; response completed too quickly to capture intermediate browser state |
| Draft generation sends silently and shows loading | in-app browser | pass | `記事を生成中…` appeared while draft streamed; no visible `完成記事を生成してください。` |
| Regenerate sends silently and shows loading | source read | pass | `handleRegenerate` passes `showUserMessage: false` and `LOADING_REGENERATE` |
| Accepted proposal card avoids permanent loading copy | source read | pass | accepted proposal now renders `記事生成を開始しました` instead of `記事を生成中…` |
| Frontend image builds | `docker compose build frontend` | pass | Next build and TypeScript completed successfully |
| Frontend lint behavior | `docker run --rm tcw-frontend-builder npm run lint` | partial | 7 known pre-existing issues: 5 `react-hooks/set-state-in-effect` errors, 2 `_props` warnings |
| No quality-number surface added | targeted `rg` scan | pass | only match was the backend prompt prohibition against quality / likes prediction numbers |

## Failures & follow-up
- Initial browser test on `http://localhost:3108` failed with `Failed to fetch` because backend CORS allows `3000/3107` but not `3108`. Verification moved to `http://localhost:3107` without changing backend CORS.
- The first draft completion check timed out because the script looked for the edit textarea while the editor was in preview mode. A follow-up page-state read confirmed generated article content and no internal draft prompt.
