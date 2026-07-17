# Testing — Research page restructure

## Slice 1

- [ ] Container build passes — `docker compose build frontend`.
- [ ] `docker compose up -d --build frontend`, hard refresh `/research`: hero shows only the h1 (no 卒業研究, no caption lines) — browser screenshot.
- [ ] Section headers read 02 背景・研究目的 / 03 関連研究 / 04 研究の位置付け / 05 研究設計 / 06 主な結果 (dark) / 07 執筆支援システムへの接続 / 08 今後の予定, in that order — screenshot walk.
- [ ] References list renders inside 03; 意義 cards render inside 04; no orphan sections.
- [ ] 背景 prose is visibly larger/bolder than other prose — zoom screenshot.
- [ ] 08 items read as plans; ΔR² highlight and all stats unchanged elsewhere.
- [ ] `git status` lists the modified files (L-005).
