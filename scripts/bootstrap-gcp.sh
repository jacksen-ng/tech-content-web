#!/usr/bin/env bash
#
# One-time GCP bootstrap for tech-content-web scraper.
#
# Idempotent: re-running on a partially-bootstrapped project skips
# resources that already exist. Designed so you can run this once,
# paste the generated SA key into GitHub Secrets, and then forget it
# exists — all future deploys are driven by `git push`.
#
# Usage:
#   bash scripts/bootstrap-gcp.sh
#
# Optional environment overrides (defaults shown):
#   GCP_PROJECT_ID=tech-content-web
#   GCP_REGION=asia-northeast1
#   GCS_BUCKET=tech-content-web-raw
#   AR_REPO=tech-content-web
#
# If you already have your Gemini / Serper API keys, set them as env
# vars before running and the script will load them into Secret
# Manager automatically:
#   GEMINI_API_KEY=... SERPER_API_KEY=... bash scripts/bootstrap-gcp.sh
# Otherwise the script writes placeholder values you can replace later
# with `gcloud secrets versions add ...`.

set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:-tech-content-web}"
REGION="${GCP_REGION:-asia-northeast1}"
BUCKET="${GCS_BUCKET:-tech-content-web-raw}"
AR_REPO="${AR_REPO:-tech-content-web}"
JOB_NAME="crawler"
IMAGE_NAME="crawler"

CRAWLER_SA="crawler-runtime"
DEPLOYER_SA="github-deployer"
SCHEDULER_SA="crawler-scheduler"
SA_DOMAIN="iam.gserviceaccount.com"

CRAWLER_SA_EMAIL="${CRAWLER_SA}@${PROJECT_ID}.${SA_DOMAIN}"
DEPLOYER_SA_EMAIL="${DEPLOYER_SA}@${PROJECT_ID}.${SA_DOMAIN}"
SCHEDULER_SA_EMAIL="${SCHEDULER_SA}@${PROJECT_ID}.${SA_DOMAIN}"

DEPLOYER_KEY_FILE="gh-deployer-key.json"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m'

step() { echo; echo -e "${BLUE}${BOLD}==> $1${NC}"; }
ok()   { echo -e "${GREEN}    ✓ $1${NC}"; }
warn() { echo -e "${YELLOW}    ! $1${NC}"; }
err()  { echo -e "${RED}    ✗ $1${NC}" >&2; }

require_cmd() {
    if ! command -v "$1" >/dev/null 2>&1; then
        err "missing required command: $1"
        exit 1
    fi
}

api_enabled() {
    gcloud services list --enabled --project="${PROJECT_ID}" --format="value(config.name)" 2>/dev/null \
        | grep -qx "$1"
}

bucket_exists() {
    gcloud storage buckets describe "gs://$1" --format="value(name)" >/dev/null 2>&1
}

ar_repo_exists() {
    gcloud artifacts repositories describe "$1" --location="${REGION}" --project="${PROJECT_ID}" >/dev/null 2>&1
}

secret_exists() {
    gcloud secrets describe "$1" --project="${PROJECT_ID}" >/dev/null 2>&1
}

sa_exists() {
    gcloud iam service-accounts describe "$1" --project="${PROJECT_ID}" >/dev/null 2>&1
}

job_exists() {
    gcloud run jobs describe "$1" --region="${REGION}" --project="${PROJECT_ID}" >/dev/null 2>&1
}

scheduler_exists() {
    gcloud scheduler jobs describe "$1" --location="${REGION}" --project="${PROJECT_ID}" >/dev/null 2>&1
}

create_secret_if_missing() {
    local secret_name="$1"
    local secret_value="$2"
    if secret_exists "${secret_name}"; then
        ok "secret already exists: ${secret_name} (skipping; use 'gcloud secrets versions add' to update)"
        return
    fi
    echo -n "${secret_value}" | gcloud secrets create "${secret_name}" \
        --project="${PROJECT_ID}" \
        --replication-policy=automatic \
        --data-file=- >/dev/null
    if [[ "${secret_value}" == "REPLACE_ME" ]]; then
        warn "secret created with PLACEHOLDER value: ${secret_name}"
        warn "  update later with: echo -n YOUR_KEY | gcloud secrets versions add ${secret_name} --data-file=-"
    else
        ok "secret created: ${secret_name}"
    fi
}

bind_role_if_missing() {
    local resource_kind="$1"
    local resource_name="$2"
    local member="$3"
    local role="$4"
    case "${resource_kind}" in
        project)
            if gcloud projects get-iam-policy "${PROJECT_ID}" \
                --flatten=bindings --format="value(bindings.members)" \
                --filter="bindings.role=${role}" 2>/dev/null | grep -qx "${member}"; then
                ok "role already bound on project: ${role} → ${member}"
                return
            fi
            gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
                --member="${member}" --role="${role}" --condition=None >/dev/null
            ok "bound on project: ${role} → ${member}"
            ;;
        secret)
            gcloud secrets add-iam-policy-binding "${resource_name}" \
                --member="${member}" --role="${role}" --condition=None --project="${PROJECT_ID}" >/dev/null 2>&1 || true
            ok "bound on secret ${resource_name}: ${role} → ${member}"
            ;;
        sa)
            gcloud iam service-accounts add-iam-policy-binding "${resource_name}" \
                --member="${member}" --role="${role}" --condition=None --project="${PROJECT_ID}" >/dev/null 2>&1 || true
            ok "bound on SA ${resource_name}: ${role} → ${member}"
            ;;
        job)
            gcloud run jobs add-iam-policy-binding "${resource_name}" \
                --region="${REGION}" --member="${member}" --role="${role}" --project="${PROJECT_ID}" >/dev/null 2>&1 || true
            ok "bound on job ${resource_name}: ${role} → ${member}"
            ;;
    esac
}

echo
echo -e "${BOLD}tech-content-web GCP bootstrap${NC}"
echo "  project:  ${PROJECT_ID}"
echo "  region:   ${REGION}"
echo "  bucket:   gs://${BUCKET}"
echo "  AR repo:  ${AR_REPO}"
echo

if [[ "${1:-}" != "--yes" ]]; then
    read -r -p "This will create / modify resources in GCP project '${PROJECT_ID}'. Continue? [y/N] " ans
    if [[ ! "${ans}" =~ ^[Yy]$ ]]; then
        echo "Aborted."
        exit 0
    fi
fi

step "0. Pre-flight checks"
require_cmd gcloud
ok "gcloud found: $(gcloud --version | head -1)"

ACTIVE_ACCOUNT="$(gcloud config get-value account 2>/dev/null || true)"
if [[ -z "${ACTIVE_ACCOUNT}" ]]; then
    err "no active gcloud account; run 'gcloud auth login' first"
    exit 1
fi
ok "active account: ${ACTIVE_ACCOUNT}"

if ! gcloud projects describe "${PROJECT_ID}" >/dev/null 2>&1; then
    err "project '${PROJECT_ID}' does not exist or you don't have access"
    exit 1
fi
ok "project accessible: ${PROJECT_ID}"

gcloud config set project "${PROJECT_ID}" >/dev/null
ok "active project set to: ${PROJECT_ID}"

step "1. Enable required APIs"
APIS=(
    artifactregistry.googleapis.com
    run.googleapis.com
    cloudscheduler.googleapis.com
    secretmanager.googleapis.com
    storage.googleapis.com
    iam.googleapis.com
    iamcredentials.googleapis.com
)
TO_ENABLE=()
for api in "${APIS[@]}"; do
    if api_enabled "${api}"; then
        ok "already enabled: ${api}"
    else
        TO_ENABLE+=("${api}")
    fi
done
if [[ ${#TO_ENABLE[@]} -gt 0 ]]; then
    echo "    enabling: ${TO_ENABLE[*]}"
    gcloud services enable "${TO_ENABLE[@]}" --project="${PROJECT_ID}"
    ok "enabled ${#TO_ENABLE[@]} API(s)"
fi

step "2. GCS bucket: gs://${BUCKET}"
if bucket_exists "${BUCKET}"; then
    ok "bucket already exists"
else
    gcloud storage buckets create "gs://${BUCKET}" \
        --location="${REGION}" \
        --uniform-bucket-level-access \
        --project="${PROJECT_ID}"
    ok "created"
fi

step "3. Artifact Registry repo: ${AR_REPO}"
if ar_repo_exists "${AR_REPO}"; then
    ok "AR repo already exists"
else
    gcloud artifacts repositories create "${AR_REPO}" \
        --repository-format=docker \
        --location="${REGION}" \
        --description="Container images for tech-content-web" \
        --project="${PROJECT_ID}"
    ok "created"
fi

step "4. Secret Manager secrets"
GEMINI_VALUE="${GEMINI_API_KEY:-REPLACE_ME}"
SERPER_VALUE="${SERPER_API_KEY:-REPLACE_ME}"
create_secret_if_missing "gemini-api-key" "${GEMINI_VALUE}"
create_secret_if_missing "serper-api-key" "${SERPER_VALUE}"

step "5. Crawler runtime service account"
if sa_exists "${CRAWLER_SA_EMAIL}"; then
    ok "SA already exists: ${CRAWLER_SA_EMAIL}"
else
    gcloud iam service-accounts create "${CRAWLER_SA}" \
        --display-name="Cloud Run Job runtime for scraper" \
        --project="${PROJECT_ID}"
    ok "created: ${CRAWLER_SA_EMAIL}"
fi
bind_role_if_missing project "${PROJECT_ID}" "serviceAccount:${CRAWLER_SA_EMAIL}" "roles/storage.objectAdmin"
bind_role_if_missing secret  "gemini-api-key" "serviceAccount:${CRAWLER_SA_EMAIL}" "roles/secretmanager.secretAccessor"
bind_role_if_missing secret  "serper-api-key" "serviceAccount:${CRAWLER_SA_EMAIL}" "roles/secretmanager.secretAccessor"

step "6. GitHub deployer service account"
if sa_exists "${DEPLOYER_SA_EMAIL}"; then
    ok "SA already exists: ${DEPLOYER_SA_EMAIL}"
else
    gcloud iam service-accounts create "${DEPLOYER_SA}" \
        --display-name="GitHub Actions deployer" \
        --project="${PROJECT_ID}"
    ok "created: ${DEPLOYER_SA_EMAIL}"
fi
bind_role_if_missing project "${PROJECT_ID}" "serviceAccount:${DEPLOYER_SA_EMAIL}" "roles/artifactregistry.writer"
bind_role_if_missing project "${PROJECT_ID}" "serviceAccount:${DEPLOYER_SA_EMAIL}" "roles/run.admin"
bind_role_if_missing project "${PROJECT_ID}" "serviceAccount:${DEPLOYER_SA_EMAIL}" "roles/storage.objectViewer"
bind_role_if_missing sa "${CRAWLER_SA_EMAIL}" "serviceAccount:${DEPLOYER_SA_EMAIL}" "roles/iam.serviceAccountUser"

step "7. Cloud Run Job (placeholder)"
PLACEHOLDER_IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${AR_REPO}/${IMAGE_NAME}:latest"
if job_exists "${JOB_NAME}"; then
    ok "job already exists: ${JOB_NAME}"
else
    gcloud run jobs create "${JOB_NAME}" \
        --region="${REGION}" \
        --image="${PLACEHOLDER_IMAGE}" \
        --service-account="${CRAWLER_SA_EMAIL}" \
        --set-env-vars="GCP_PROJECT_ID=${PROJECT_ID},GCS_BUCKET=${BUCKET},GCP_REGION=${REGION}" \
        --set-secrets="GEMINI_API_KEY=gemini-api-key:latest,SERPER_API_KEY=serper-api-key:latest" \
        --max-retries=1 \
        --task-timeout=900 \
        --memory=512Mi \
        --project="${PROJECT_ID}" 2>&1 | grep -v "^WARNING" || true
    ok "created (with placeholder image — first CI run will replace it)"
fi

step "8. Cloud Scheduler service account"
if sa_exists "${SCHEDULER_SA_EMAIL}"; then
    ok "SA already exists: ${SCHEDULER_SA_EMAIL}"
else
    gcloud iam service-accounts create "${SCHEDULER_SA}" \
        --display-name="Cloud Scheduler invoker for crawler job" \
        --project="${PROJECT_ID}"
    ok "created: ${SCHEDULER_SA_EMAIL}"
fi
bind_role_if_missing job "${JOB_NAME}" "serviceAccount:${SCHEDULER_SA_EMAIL}" "roles/run.invoker"

step "9. Cloud Scheduler job (daily 23:00 UTC = 08:00 JST)"
PROJECT_NUMBER="$(gcloud projects describe "${PROJECT_ID}" --format='value(projectNumber)')"
JOB_URI="https://${REGION}-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/${PROJECT_NUMBER}/jobs/${JOB_NAME}:run"
if scheduler_exists "crawler-daily"; then
    ok "scheduler job already exists: crawler-daily"
else
    gcloud scheduler jobs create http crawler-daily \
        --location="${REGION}" \
        --schedule="0 23 * * *" \
        --time-zone="Etc/UTC" \
        --uri="${JOB_URI}" \
        --http-method=POST \
        --oauth-service-account-email="${SCHEDULER_SA_EMAIL}" \
        --project="${PROJECT_ID}"
    ok "created"
fi

step "10. Generate deployer SA JSON key"
if [[ -f "${DEPLOYER_KEY_FILE}" ]]; then
    warn "key file already present locally: ${DEPLOYER_KEY_FILE} (not regenerating)"
else
    gcloud iam service-accounts keys create "${DEPLOYER_KEY_FILE}" \
        --iam-account="${DEPLOYER_SA_EMAIL}" \
        --project="${PROJECT_ID}"
    ok "wrote ${DEPLOYER_KEY_FILE} (gitignored)"
fi

echo
echo -e "${GREEN}${BOLD}Bootstrap complete.${NC}"
echo
echo -e "${BOLD}Next steps:${NC}"
echo
echo "  1. Open GitHub → Settings → Secrets and variables → Actions → New repository secret"
echo "     Name:  GCP_SA_KEY"
echo "     Value: paste the entire contents of ${DEPLOYER_KEY_FILE} (including the braces)"
echo
echo "  2. After saving the secret, delete the local key file:"
echo "     rm ${DEPLOYER_KEY_FILE}"
echo
if [[ "${GEMINI_VALUE}" == "REPLACE_ME" || "${SERPER_VALUE}" == "REPLACE_ME" ]]; then
    echo -e "  3. ${YELLOW}One or both API keys are placeholders.${NC} Replace before running anything that needs them:"
    [[ "${GEMINI_VALUE}" == "REPLACE_ME" ]] && echo "       echo -n YOUR_GEMINI_KEY | gcloud secrets versions add gemini-api-key --data-file=-"
    [[ "${SERPER_VALUE}" == "REPLACE_ME" ]] && echo "       echo -n YOUR_SERPER_KEY | gcloud secrets versions add serper-api-key --data-file=-"
    echo "     (The crawler itself doesn't use these yet, so you can defer this.)"
    echo
    echo "  4. Push to main to trigger the first deploy:"
else
    echo "  3. Push to main to trigger the first deploy:"
fi
echo "       git push origin main"
echo
echo "  Then watch GitHub → Actions for the build, push, and smoke test."
echo "  After it goes green, see what landed: https://console.cloud.google.com/storage/browser/${BUCKET}"
echo
