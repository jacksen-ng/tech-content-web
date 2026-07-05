# Testing — OpenAI GPT-5.4 nano model

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Model-string update
- [x] Backend defaults reference `gpt-5.4-nano` — verify via `docker compose run --rm -T backend python -c "from core.config import Settings; from agents.providers.openai_provider import DEFAULT_MODEL; assert Settings.model_fields['OPENAI_MODEL'].default == 'gpt-5.4-nano'; assert DEFAULT_MODEL == 'gpt-5.4-nano'; print(Settings.model_fields['OPENAI_MODEL'].default, DEFAULT_MODEL)"`
- [x] Example environment uses `gpt-5.4-nano` — verify via `docker compose run --rm -T -v \"$PWD:/workspace:ro\" backend python -c "from pathlib import Path; text = Path('/workspace/.env.example').read_text(); assert 'OPENAI_MODEL=gpt-5.4-nano' in text; print('env example ok')"`
- [x] Local environment override uses `gpt-5.4-nano` — verify via `docker compose run --rm -T -v "$PWD:/workspace:ro" backend python -c "from pathlib import Path; lines = [line.strip() for line in Path('/workspace/.env').read_text().splitlines() if line.startswith('OPENAI_MODEL=')]; assert lines == ['OPENAI_MODEL=gpt-5.4-nano']; print('local env model ok')"`
- [x] Frontend model label displays `OpenAI GPT-5.4 nano` — verify via source scan, Docker frontend build, and browser smoke check.
- [x] Backend Docker build passes — verify via `docker compose build backend`.
- [x] Frontend Docker build passes — verify via `docker compose build frontend`.
- [x] No active runtime/default/UI GPT-4o references remain outside historical docs/results — verify via targeted `rg -n "gpt-4o|GPT-4o" backend frontend .env .env.example .agents/skills/tcw-backend/SKILL.md -S`.
