#!/usr/bin/env bash
# Run the content analyzer end-to-end inside Docker (no host pip install).
#
# Builds the existing backend image, then runs `python -m pipelines.rebuild_knowledge`
# with the host's gcloud ADC mounted for GCS auth and ./reports/ bind-mounted
# for output.
#
# Output: ./reports/<jst-date>/report.md  +  ./reports/<jst-date>/features.json
#
# Prereqs:
#   - Docker installed and running
#   - `gcloud auth application-default login` has been run on the host
#   - .env at the repo root containing at least GEMINI_API_KEY
#     (analyzer still runs without it but narrative sections will be empty)

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

image_tag="tcw-analyzer:local"
reports_dir="${repo_root}/reports"
adc_dir="${HOME}/.config/gcloud"
env_file="${repo_root}/.env"

if [[ ! -d "$adc_dir" ]]; then
  echo "error: gcloud ADC directory not found at $adc_dir" >&2
  echo "run: gcloud auth application-default login" >&2
  exit 1
fi

if [[ ! -f "${adc_dir}/application_default_credentials.json" ]]; then
  echo "error: application_default_credentials.json missing under $adc_dir" >&2
  echo "run: gcloud auth application-default login" >&2
  exit 1
fi

if [[ ! -f "$env_file" ]]; then
  echo "warning: .env not found at $env_file; container will run with no env file" >&2
  env_arg=()
else
  env_arg=(--env-file "$env_file")
  if ! grep -q '^GEMINI_API_KEY=' "$env_file"; then
    echo "warning: GEMINI_API_KEY not in .env; narrator sections will be empty" >&2
  fi
fi

mkdir -p "$reports_dir"

echo "==> docker build (will use cache if requirements.txt unchanged)"
docker build -t "$image_tag" ./backend

echo "==> docker run analyzer"
docker run --rm \
  -v "${reports_dir}:/app/reports" \
  -v "${adc_dir}:/root/.config/gcloud:ro" \
  "${env_arg[@]}" \
  "$image_tag" \
  python -m pipelines.rebuild_knowledge --out /app/reports

echo "==> done. report written under ${reports_dir}/<jst-date>/"
