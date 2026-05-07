#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# TenderIQ — One-Command GCP Cloud Run Deployment
# Project: aiforbharat-495605
# Region: asia-south1 (Mumbai)
# ─────────────────────────────────────────────────────────────────────────────

set -e

PROJECT_ID="aiforbharat-495605"
REGION="asia-south1"
BACKEND_SERVICE="tenderiq-backend"
FRONTEND_SERVICE="tenderiq-frontend"
REPO_NAME="tenderiq"

echo "═══════════════════════════════════════════════════════════"
echo "  TenderIQ — Deploying to GCP Cloud Run"
echo "  Project: $PROJECT_ID | Region: $REGION"
echo "═══════════════════════════════════════════════════════════"

# ─── Step 1: Set project ─────────────────────────────────────────────────────
echo ""
echo "▶ Step 1: Setting GCP project..."
gcloud config set project $PROJECT_ID

# ─── Step 2: Enable required APIs ────────────────────────────────────────────
echo ""
echo "▶ Step 2: Enabling APIs (Cloud Run, Artifact Registry, Cloud Build)..."
gcloud services enable \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  --quiet

# ─── Step 3: Create Artifact Registry repo (if not exists) ───────────────────
echo ""
echo "▶ Step 3: Creating Artifact Registry repository..."
gcloud artifacts repositories create $REPO_NAME \
  --repository-format=docker \
  --location=$REGION \
  --description="TenderIQ Docker images" \
  --quiet 2>/dev/null || echo "  (Repository already exists, skipping)"

# ─── Step 4: Configure Docker auth ──────────────────────────────────────────
echo ""
echo "▶ Step 4: Configuring Docker authentication..."
gcloud auth configure-docker ${REGION}-docker.pkg.dev --quiet

# ─── Step 5: Build and push Backend ─────────────────────────────────────────
echo ""
echo "▶ Step 5: Building and pushing Backend image..."
BACKEND_IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/${BACKEND_SERVICE}:latest"

docker build -t $BACKEND_IMAGE ./backend
docker push $BACKEND_IMAGE

echo "  ✓ Backend image pushed: $BACKEND_IMAGE"

# ─── Step 6: Deploy Backend to Cloud Run ─────────────────────────────────────
echo ""
echo "▶ Step 6: Deploying Backend to Cloud Run..."
gcloud run deploy $BACKEND_SERVICE \
  --image $BACKEND_IMAGE \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --port 8000 \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 3 \
  --set-env-vars "ENVIRONMENT=production" \
  --quiet

# Get backend URL
BACKEND_URL=$(gcloud run services describe $BACKEND_SERVICE --region $REGION --format="value(status.url)")
echo "  ✓ Backend deployed: $BACKEND_URL"

# ─── Step 7: Build and push Frontend ────────────────────────────────────────
echo ""
echo "▶ Step 7: Building and pushing Frontend image..."
FRONTEND_IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/${FRONTEND_SERVICE}:latest"

docker build \
  --build-arg NEXT_PUBLIC_API_URL="${BACKEND_URL}/api/v1" \
  -t $FRONTEND_IMAGE \
  ./frontend

docker push $FRONTEND_IMAGE

echo "  ✓ Frontend image pushed: $FRONTEND_IMAGE"

# ─── Step 8: Deploy Frontend to Cloud Run ────────────────────────────────────
echo ""
echo "▶ Step 8: Deploying Frontend to Cloud Run..."
gcloud run deploy $FRONTEND_SERVICE \
  --image $FRONTEND_IMAGE \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --port 3000 \
  --memory 256Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 3 \
  --set-env-vars "NODE_ENV=production" \
  --quiet

# Get frontend URL
FRONTEND_URL=$(gcloud run services describe $FRONTEND_SERVICE --region $REGION --format="value(status.url)")
echo "  ✓ Frontend deployed: $FRONTEND_URL"

# ─── Step 9: Update Backend CORS with Frontend URL ───────────────────────────
echo ""
echo "▶ Step 9: Updating Backend CORS with Frontend URL..."
gcloud run services update $BACKEND_SERVICE \
  --region $REGION \
  --set-env-vars "ENVIRONMENT=production,CORS_ORIGINS=${FRONTEND_URL}" \
  --quiet

# ─── Done ────────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  ✓ DEPLOYMENT COMPLETE"
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "  Frontend:  $FRONTEND_URL"
echo "  Backend:   $BACKEND_URL"
echo "  API Docs:  $BACKEND_URL/docs"
echo "  Health:    $BACKEND_URL/api/v1/health"
echo ""
echo "  Demo Credentials:"
echo "    Operator:   officer@crpf.gov.in / demo1234"
echo "    Contractor: rajendra@constructions.co.in / demo1234"
echo ""
echo "═══════════════════════════════════════════════════════════"
