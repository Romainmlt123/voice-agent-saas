# Cloud Run Deployment Script for Voice Agent SaaS
# 
# Usage:
#   ./scripts/deploy.sh [ENVIRONMENT]
# 
# Example:
#   ./scripts/deploy.sh production

#!/bin/bash

set -e

ENVIRONMENT=${1:-staging}
PROJECT_ID=${GCP_PROJECT_ID}
REGION=${GCP_REGION:-europe-west1}
SERVICE_NAME="voice-agent-saas"

echo "🚀 Deploying Voice Agent SaaS to Cloud Run"
echo "   Environment: $ENVIRONMENT"
echo "   Project: $PROJECT_ID"
echo "   Region: $REGION"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI not found. Please install it first."
    exit 1
fi

# Authenticate
echo "🔐 Checking authentication..."
gcloud auth list

# Set project
gcloud config set project $PROJECT_ID

# Build image
echo "🏗️  Building Docker image..."
IMAGE_TAG="gcr.io/$PROJECT_ID/$SERVICE_NAME:$(git rev-parse --short HEAD)"

gcloud builds submit --tag $IMAGE_TAG

# Deploy to Cloud Run
echo "☁️  Deploying to Cloud Run..."

gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_TAG \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --memory 1Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 10 \
    --set-env-vars APP_ENV=$ENVIRONMENT

echo ""
echo "✅ Deployment complete!"
echo ""

# Get service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)')

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🌐 Service URL: $SERVICE_URL"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📱 Update Twilio webhook to:"
echo "   ${SERVICE_URL}/twilio/webhook"
echo ""
