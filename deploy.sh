#!/bin/bash

# Deployment script for Google Cloud Run
# Usage: ./deploy.sh [PROJECT_ID] [REGION]

set -e

PROJECT_ID=${1:-"your-project-id"}
REGION=${2:-"us-central1"}
SERVICE_NAME="capstone-service"
REPO_NAME="capstone-repo"
IMAGE_NAME="capstone-app"
VERSION="v1.0"

echo "🚀 Starting deployment to Google Cloud Run..."
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo "Service: $SERVICE_NAME"

# Set project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "📋 Enabling required APIs..."
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
gcloud services enable secretmanager.googleapis.com

# Create Artifact Registry repository if it doesn't exist
echo "📦 Setting up Artifact Registry..."
gcloud artifacts repositories create $REPO_NAME \
    --repository-format=docker \
    --location=$REGION \
    --description="2025 Capstone Project Container Registry" \
    2>/dev/null || echo "Repository already exists"

# Configure Docker authentication
gcloud auth configure-docker $REGION-docker.pkg.dev

# Build and push image
echo "🔨 Building Docker image..."
docker build -f Dockerfile.production -t $IMAGE_NAME:$VERSION .

echo "🏷️ Tagging image for registry..."
docker tag $IMAGE_NAME:$VERSION \
    $REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$IMAGE_NAME:$VERSION

echo "📤 Pushing image to registry..."
docker push $REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$IMAGE_NAME:$VERSION

# Create service account if it doesn't exist
echo "🔐 Setting up service account..."
gcloud iam service-accounts create capstone-service-account \
    --description="Service account for Capstone Cloud Run service" \
    --display-name="Capstone Service Account" \
    2>/dev/null || echo "Service account already exists"

# Grant secret access
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:capstone-service-account@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"

# Deploy to Cloud Run
echo "🚀 Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME \
    --image=$REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$IMAGE_NAME:$VERSION \
    --platform=managed \
    --region=$REGION \
    --service-account=capstone-service-account@$PROJECT_ID.iam.gserviceaccount.com \
    --set-env-vars="FLASK_ENV=production,GOOGLE_CLOUD_PROJECT=$PROJECT_ID" \
    --memory=512Mi \
    --cpu=1 \
    --min-instances=0 \
    --max-instances=10 \
    --concurrency=80 \
    --timeout=300 \
    --port=8080 \
    --allow-unauthenticated

echo "✅ Deployment completed successfully!"

# Get service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)")
echo "🌐 Service URL: $SERVICE_URL"

# Test health endpoint
echo "🏥 Testing health endpoint..."
curl -f "$SERVICE_URL/health" || echo "Health check failed"

echo "🎉 Deployment process completed!"
echo "Next steps:"
echo "1. Set up secrets in Google Cloud Secret Manager"
echo "2. Configure your database"
echo "3. Test all endpoints"
