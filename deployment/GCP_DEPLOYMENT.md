# GCP Deployment Configuration

> **PLACEHOLDER** — GCP project details, service account credentials, and deployment
> configuration will be added here once provided.

---

## Planned Architecture (GCP)

```
┌─────────────────────────────────────────────────────────────┐
│                    Google Cloud Platform                      │
│                                                             │
│  ┌─────────────────┐     ┌─────────────────┐              │
│  │  Cloud Run       │     │  Cloud Run       │              │
│  │  (Frontend)      │     │  (Backend API)   │              │
│  │  Next.js SSR     │────▶│  FastAPI + ML    │              │
│  │  Port 3000       │     │  Port 8000       │              │
│  └─────────────────┘     └────────┬─────────┘              │
│                                    │                         │
│          ┌─────────────────────────┼──────────────┐         │
│          │                         │              │         │
│  ┌───────▼───────┐  ┌─────────────▼──┐  ┌───────▼───────┐ │
│  │ Cloud SQL      │  │ Cloud Storage   │  │ Vertex AI     │ │
│  │ (PostgreSQL)   │  │ (Documents)     │  │ (Gemini API)  │ │
│  └───────────────┘  └────────────────┘  └───────────────┘ │
│                                                             │
│  ┌───────────────┐  ┌────────────────┐                    │
│  │ Cloud Memorystore│ │ Document AI    │                    │
│  │ (Redis)        │  │ (OCR)          │                    │
│  └───────────────┘  └────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

## Services to Configure

| Service | Purpose | Config Needed |
|---------|---------|---------------|
| **Cloud Run (Backend)** | FastAPI application | Container image, env vars, min/max instances |
| **Cloud Run (Frontend)** | Next.js application | Container image, API URL env var |
| **Cloud SQL** | PostgreSQL database | Instance size, connection string |
| **Cloud Storage** | Document file storage | Bucket name, CORS config |
| **Vertex AI** | Gemini API access | API key or service account |
| **Document AI** | OCR for scanned docs | Processor ID |
| **Memorystore** | Redis for task queue | Instance size |
| **Cloud Build** | CI/CD pipeline | Trigger config |
| **Artifact Registry** | Docker image storage | Repository name |

## Environment Variables Needed

```bash
# Backend
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@/tenderiq?host=/cloudsql/PROJECT:REGION:INSTANCE
REDIS_URL=redis://MEMORYSTORE_IP:6379/0
GCS_BUCKET=tenderiq-documents
GOOGLE_CLOUD_PROJECT=<PROJECT_ID>
VERTEX_AI_LOCATION=asia-south1
GEMINI_MODEL=gemini-1.5-pro

# Frontend
NEXT_PUBLIC_API_URL=https://api.tenderiq.example.com/api/v1
```

## Deployment Commands (Placeholder)

```bash
# TODO: Fill in once GCP project details are provided

# 1. Set project
gcloud config set project <PROJECT_ID>

# 2. Enable APIs
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  sqladmin.googleapis.com \
  storage.googleapis.com \
  aiplatform.googleapis.com \
  documentai.googleapis.com \
  artifactregistry.googleapis.com

# 3. Build and deploy backend
gcloud builds submit --tag gcr.io/<PROJECT_ID>/tenderiq-backend ./backend
gcloud run deploy tenderiq-backend \
  --image gcr.io/<PROJECT_ID>/tenderiq-backend \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars "..." \
  --min-instances 0 \
  --max-instances 10

# 4. Build and deploy frontend
gcloud builds submit --tag gcr.io/<PROJECT_ID>/tenderiq-frontend ./frontend
gcloud run deploy tenderiq-frontend \
  --image gcr.io/<PROJECT_ID>/tenderiq-frontend \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars "NEXT_PUBLIC_API_URL=https://tenderiq-backend-xxxxx.run.app/api/v1"

# 5. Create Cloud SQL instance
gcloud sql instances create tenderiq-db \
  --database-version=POSTGRES_16 \
  --tier=db-f1-micro \
  --region=asia-south1

# 6. Create storage bucket
gsutil mb -l asia-south1 gs://tenderiq-documents
```

## CI/CD Pipeline (cloudbuild.yaml)

```yaml
# TODO: Configure once GCP project is set up
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/tenderiq-backend', './backend']
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/tenderiq-backend']
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    args: ['gcloud', 'run', 'deploy', 'tenderiq-backend', '--image', 'gcr.io/$PROJECT_ID/tenderiq-backend', '--region', 'asia-south1']
```

## Cost Estimate (Prototype)

| Service | Estimated Monthly Cost |
|---------|----------------------|
| Cloud Run (2 services, low traffic) | ~$5-15 |
| Cloud SQL (db-f1-micro) | ~$10 |
| Cloud Storage (< 1GB) | ~$0.02 |
| Vertex AI (Gemini, low usage) | ~$5-20 |
| Document AI (< 100 pages/month) | ~$1.50 |
| **Total (prototype)** | **~$25-50/month** |

---

## Action Items

- [ ] Provide GCP project ID
- [ ] Set up service account with required permissions
- [ ] Configure Vertex AI API access
- [ ] Set up Document AI processor
- [ ] Configure custom domain (optional)
- [ ] Set up Cloud Build triggers for CI/CD
