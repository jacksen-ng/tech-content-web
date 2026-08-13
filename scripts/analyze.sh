#!/usr/bin/env bash
# Run the content analyzer end-to-end inside Docker (no host pip install).
#
# Builds the existing backend image, then runs `python -m pipelines.rebuild_knowledge`
# with ./reports/ bind-mounted for output. Object storage is reached over the
# S3 API using the S3_* variables from .env -- no ambient cloud identity.
#
# Output: ./reports/<jst-date>/report.md  +  ./reports/<jst-date>/features.json
#
# Prereqs:
#   - Docker installed and running
#   - .env at the repo root containing S3_ENDPOINT_URL, S3_BUCKET,
#     S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY (the analyzer reads the corpus
#     through them and cannot run without them)
#   - optionally GEMINI_API_KEY in the same .env
#     (analyzer still runs without it but narrative sections will be empty)

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

image_tag="tcw-analyzer:local"
reports_dir="${repo_root}/reports"
env_file="${repo_root}/.env"

if [[ ! -f "$env_file" ]]; then
  echo "error: .env not found at $env_file" >&2
  echo "the analyzer reads the corpus over the S3 API and needs S3_* there" >&2
  exit 1
fi

env_arg=(--env-file "$env_file")

missing=()
for var in S3_ENDPOINT_URL S3_BUCKET S3_ACCESS_KEY_ID S3_SECRET_ACCESS_KEY; do
  grep -q "^${var}=" "$env_file" || missing+=("$var")
done

if (( ${#missing[@]} > 0 )); then
  echo "error: missing in $env_file: ${missing[*]}" >&2
  echo "the analyzer cannot read the corpus without them" >&2
  exit 1
fi

if ! grep -q '^GEMINI_API_KEY=' "$env_file"; then
  echo "warning: GEMINI_API_KEY not in .env; narrator sections will be empty" >&2
fi

mkdir -p "$reports_dir"

echo "==> docker build (will use cache if requirements.txt unchanged)"
docker build -t "$image_tag" ./backend

echo "==> docker run analyzer"
docker run --rm \
  -v "${reports_dir}:/app/reports" \
  "${env_arg[@]}" \
  "$image_tag" \
  python -m pipelines.rebuild_knowledge --out /app/reports

echo "==> done. report written under ${reports_dir}/<jst-date>/"
