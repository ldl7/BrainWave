#!/bin/bash

# Script to set up secrets in Google Cloud Secret Manager
# Usage: ./setup-secrets.sh [PROJECT_ID]

set -e

PROJECT_ID=${1:-"your-project-id"}

echo "🔐 Setting up secrets in Google Cloud Secret Manager..."
echo "Project: $PROJECT_ID"

# Set project
gcloud config set project $PROJECT_ID

# Function to create or update secret
create_secret() {
    local secret_name=$1
    local secret_value=$2
    
    echo "Setting up secret: $secret_name"
    
    # Try to create the secret
    if gcloud secrets create $secret_name --data-file=- <<< "$secret_value" 2>/dev/null; then
        echo "✅ Created secret: $secret_name"
    else
        # If creation fails, update existing secret
        echo "Secret $secret_name already exists, updating..."
        echo "$secret_value" | gcloud secrets versions add $secret_name --data-file=-
        echo "✅ Updated secret: $secret_name"
    fi
}

# Prompt for secrets
echo "Please provide the following secrets:"

read -s -p "Enter SECRET_KEY (or press Enter to generate): " SECRET_KEY
echo
if [ -z "$SECRET_KEY" ]; then
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    echo "Generated SECRET_KEY"
fi

read -s -p "Enter OPENAI_API_KEY: " OPENAI_API_KEY
echo

read -s -p "Enter DATABASE_URL (or press Enter for default SQLite): " DATABASE_URL
echo
if [ -z "$DATABASE_URL" ]; then
    DATABASE_URL="sqlite:///chat_app.db"
    echo "Using default SQLite DATABASE_URL"
fi

# Create secrets
create_secret "SECRET_KEY" "$SECRET_KEY"
create_secret "OPENAI_API_KEY" "$OPENAI_API_KEY"
create_secret "DATABASE_URL" "$DATABASE_URL"

echo "🎉 All secrets have been set up successfully!"
echo "You can now deploy your application using ./deploy.sh"
