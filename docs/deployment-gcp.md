# GCP Deployment Guide — Scraper (Cloud Run Job + Cloud Scheduler)

End-to-end recipe for taking the scraper from a fresh GCP project to a
scheduled, auto-deploying production job. Run these commands once, then
GitHub Actions handles every subsequent code change.

> Authentication choice: this guide uses a Service Account JSON key
> stored in a GitHub repo secret. Workload Identity Federation is the
> longer-term-correct answer (no long-lived keys) and is worth migrating
> to once the demo is stable; see §8 for the migration path.

---

## 0. Prerequisites

- A GCP project named **`tech-content-web`** (or change `GCP_PROJECT_ID` below to match yours)
- Billing enabled on the project
- `gcloud` CLI installed locally (`gcloud --version` should work)
- You are logged in: `gcloud auth login` and `gcloud config set project tech-content-web`
- The GitHub repo `tech-content-web` exists and you can push to `main`

---

## 1. Enable required APIs (one-time)

```bash
gcloud services enable \
  artifactregistry.googleapis.com \
  run.googleapis.com \
  cloudscheduler.googleapis.com \
  secretmanager.googleapis.com \
  storage.googleapis.com \
  iam.googleapis.com
```

This takes a minute or two. If you ever see "API not enabled" later, come back here.

---

## 2. Create the GCS bucket

```bash
gcloud storage buckets create gs://tech-content-web-raw \
  --location=asia-northeast1 \
  --uniform-bucket-level-access
```

If you get `HTTPError 409: Your previous request to create the named bucket succeeded and you already own it`, you already have it — move on.

If the name is taken globally (rare but possible), pick another like `tech-content-web-raw-1` and remember to also update:
- `backend/core/config.py` → `GCS_BUCKET` default
- `.github/workflows/deploy.yml` → `GCS_BUCKET` env

---

## 3. Create the Artifact Registry repo

```bash
gcloud artifacts repositories create tech-content-web \
  --repository-format=docker \
  --location=asia-northeast1 \
  --description="Container images for tech-content-web"
```

---

## 4. Store API keys in Secret Manager

```bash
echo -n "YOUR_GEMINI_KEY_HERE" | \
  gcloud secrets create gemini-api-key --data-file=-

echo -n "YOUR_SERPER_KEY_HERE" | \
  gcloud secrets create serper-api-key --data-file=-
```

(If a secret already exists, use `gcloud secrets versions add gemini-api-key --data-file=-` to add a new version instead.)

Verify:
```bash
gcloud secrets list
```

> The crawler itself doesn't currently use these — they're for later
> rounds (analyzer / chat). Creating them now means deploy commands
> don't need to be edited when those features land.

---

## 5. Create two service accounts

We use two distinct service accounts so blast radius is contained:

| SA | Purpose | Roles needed |
|---|---|---|
| `crawler-runtime` | Runs inside the Cloud Run Job container | GCS write, Secret access |
| `github-deployer` | Used by GitHub Actions to push images + update jobs | Artifact Registry write, Cloud Run admin, IAM SA user |

### 5a. Crawler runtime SA

```bash
gcloud iam service-accounts create crawler-runtime \
  --display-name="Cloud Run Job runtime for scraper"

CRAWLER_SA="crawler-runtime@tech-content-web.iam.gserviceaccount.com"

gcloud projects add-iam-policy-binding tech-content-web \
  --member="serviceAccount:${CRAWLER_SA}" \
  --role="roles/storage.objectAdmin"

gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:${CRAWLER_SA}" \
  --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding serper-api-key \
  --member="serviceAccount:${CRAWLER_SA}" \
  --role="roles/secretmanager.secretAccessor"
```

### 5b. GitHub deployer SA

```bash
gcloud iam service-accounts create github-deployer \
  --display-name="GitHub Actions deployer"

GH_SA="github-deployer@tech-content-web.iam.gserviceaccount.com"

gcloud projects add-iam-policy-binding tech-content-web \
  --member="serviceAccount:${GH_SA}" \
  --role="roles/artifactregistry.writer"

gcloud projects add-iam-policy-binding tech-content-web \
  --member="serviceAccount:${GH_SA}" \
  --role="roles/run.admin"

gcloud iam service-accounts add-iam-policy-binding ${CRAWLER_SA} \
  --member="serviceAccount:${GH_SA}" \
  --role="roles/iam.serviceAccountUser"

gcloud projects add-iam-policy-binding tech-content-web \
  --member="serviceAccount:${GH_SA}" \
  --role="roles/storage.objectViewer"
```

The last binding lets the smoke test list bucket contents after the job runs.

### 5c. Download a JSON key for the deployer SA

```bash
gcloud iam service-accounts keys create gh-deployer-key.json \
  --iam-account=${GH_SA}
```

This writes `gh-deployer-key.json` to your current directory. **Do not commit this file.** You'll paste its contents into GitHub Secrets, then delete the local file.

---

## 6. Add the JSON key to GitHub Secrets

1. Open https://github.com/<your-org>/tech-content-web/settings/secrets/actions
2. Click **New repository secret**
3. Name: `GCP_SA_KEY`
4. Value: paste the entire contents of `gh-deployer-key.json` (including the braces)
5. Save

Then locally:
```bash
rm gh-deployer-key.json
```

---

## 7. Create the Cloud Run Job (initial placeholder)

The Job needs to exist before GitHub Actions can update it. Create it pointing at a placeholder image — the first CI run will replace it.

```bash
gcloud run jobs create crawler \
  --region=asia-northeast1 \
  --image="asia-northeast1-docker.pkg.dev/tech-content-web/tech-content-web/crawler:latest" \
  --service-account=${CRAWLER_SA} \
  --set-env-vars="GCP_PROJECT_ID=tech-content-web,GCS_BUCKET=tech-content-web-raw,GCP_REGION=asia-northeast1" \
  --set-secrets="GEMINI_API_KEY=gemini-api-key:latest,SERPER_API_KEY=serper-api-key:latest" \
  --max-retries=1 \
  --task-timeout=900 \
  --memory=512Mi
```

This will warn that the image doesn't exist yet — that's expected. The first GitHub Actions run will push the image and the Job will start working.

**Why these settings**:
- `--task-timeout=900` (15 min) — generous for 3 sources, each with up to 5 article-body fetches
- `--memory=512Mi` — matches ai-news's Lambda; can shrink later
- `--max-retries=1` — Cloud Run Jobs default to 3; one retry is enough for transient failures
- `--set-secrets` — Cloud Run injects these as plain env vars at container start; the code reads `os.environ["GEMINI_API_KEY"]`. No `google-cloud-secret-manager` library needed.

---

## 8. Create the Cloud Scheduler job

Cloud Scheduler invokes the Cloud Run Job over HTTPS using its own service account. Set that up first:

```bash
gcloud iam service-accounts create crawler-scheduler \
  --display-name="Cloud Scheduler invoker for crawler job"

SCHED_SA="crawler-scheduler@tech-content-web.iam.gserviceaccount.com"

gcloud run jobs add-iam-policy-binding crawler \
  --region=asia-northeast1 \
  --member="serviceAccount:${SCHED_SA}" \
  --role="roles/run.invoker"
```

Then create the schedule. Cron `0 23 * * *` = daily at 23:00 UTC = 08:00 JST next day (same as the ai-news schedule).

```bash
PROJECT_NUMBER=$(gcloud projects describe tech-content-web --format='value(projectNumber)')

gcloud scheduler jobs create http crawler-daily \
  --location=asia-northeast1 \
  --schedule="0 23 * * *" \
  --time-zone="Etc/UTC" \
  --uri="https://asia-northeast1-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/${PROJECT_NUMBER}/jobs/crawler:run" \
  --http-method=POST \
  --oauth-service-account-email=${SCHED_SA}
```

---

## 9. Trigger the first deploy

```bash
git add backend .github docs scripts
git commit -m "Add scraper backend and GCP deploy pipeline"
git push origin main
```

(Pushing requires your explicit go-ahead in this session — Claude will not run the git commands for you.)

Watch the GitHub Actions tab: the workflow should
1. Authenticate
2. Build the Docker image
3. Push to Artifact Registry
4. Update the Cloud Run Job to use the new image
5. Execute the Job once as a smoke test
6. Verify at least one file landed in `gs://tech-content-web-raw/raw-blogs/.../{today}/`

---

## 10. Manual triggers (useful for debugging)

Run the Job on demand:
```bash
gcloud run jobs execute crawler --region=asia-northeast1 --wait
```

Trigger the scheduled job immediately:
```bash
gcloud scheduler jobs run crawler-daily --location=asia-northeast1
```

Tail logs:
```bash
gcloud beta run jobs logs read crawler --region=asia-northeast1 --limit=100
```

List what landed in GCS today:
```bash
gcloud storage ls "gs://tech-content-web-raw/raw-blogs/**/$(date -u +%F)/"
```

Inspect a single scraped file:
```bash
gcloud storage cat gs://tech-content-web-raw/raw-blogs/anthropic/2026-05-17/some-slug.json
```

---

## 11. Cleanup (if you need to start over)

```bash
gcloud scheduler jobs delete crawler-daily --location=asia-northeast1
gcloud run jobs delete crawler --region=asia-northeast1
gcloud artifacts repositories delete tech-content-web --location=asia-northeast1
gcloud storage rm -r gs://tech-content-web-raw
```

These are destructive — Claude will not run them for you without explicit per-action approval.

---

## 12. Future migration: JSON key → Workload Identity Federation

Once the demo is stable, replace the long-lived JSON key with WIF:

1. Create a Workload Identity Pool + GitHub OIDC provider in GCP
2. Bind the `github-deployer` SA to the pool, scoped to your repo
3. In the workflow, swap the `auth` step from `credentials_json` to `workload_identity_provider` + `service_account`
4. Delete the JSON key from GitHub Secrets and from the SA

The rest of the workflow does not change. This eliminates the long-lived key and is the GCP-recommended pattern for CI.
