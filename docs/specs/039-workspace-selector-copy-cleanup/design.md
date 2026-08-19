# Design — Workspace selector copy cleanup

## Flows
The user opens `/workspace`, sees the unchanged main question and two workflow actions, then chooses
either action exactly as before. No step is added or removed from the interaction flow.

## Layout & states
- In the default initial state, show `どのように始めますか？` directly, followed by the existing two
  workflow cards.
- Each card keeps its icon, arrow, title, visual treatment, disabled state, and click target, but no
  explanatory paragraph.
- Content removal compacts the existing layout naturally. No placeholder, spacer, replacement label,
  or new visual element is introduced.
- Loading, empty, error, selected-workflow, and editor states are unchanged.

## Copy
- Keep: `どのように始めますか？`
- Keep: `既存の記事を改善`
- Keep: `新しく記事を作る`
- Remove: `WRITING WORKSPACE`
- Remove: `今ある素材に合わせて、記事づくりの入口を選んでください。`
- Remove: `下書きやメモを貼り付けて、構成・説明・Markdown を整えます。`
- Remove: `テーマやラフなメモから、質問・構成案・Markdown 下書きまで進めます。`

## Decided by user
Remove the four small helper texts from the workspace's initial workflow selector without replacing
them or changing the workflow actions.
