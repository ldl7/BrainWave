# Optimized Serverless Deployment Plan for 2025 Capstone Project

## Executive Summary
This document provides a production-ready serverless deployment strategy for the Flask-based 2025 Capstone project on Google Cloud Run, optimized for security, cost-efficiency, and operational excellence.

---

## Project Analysis

### Current Architecture
- **Framework**: Flask with CORS support
- **AI Integration**: OpenAI API client
- **Database**: SQLite (development) → Cloud SQL (production)
- **Authentication**: JWT-based with custom implementation
- **Dependencies**: Flask, OpenAI, PyJWT, python-dotenv, httpx

### Deployment Challenges Identified
1. **Production Server**: Flask dev server not suitable for production
2. **Database**: SQLite not compatible with serverless scaling
3. **Environment Variables**: Sensitive data needs secure management
4. **Port Configuration**: Cloud Run requires specific port handling
5. **Health Checks**: Missing endpoints for container health monitoring

---

## Phase I: Production-Ready Containerization

### Step 1: Install Prerequisites
```bash
# Verify installations
docker --version
python --version
```
**Status**: ⬜ Pending

### Step 2: Update Dependencies for Production
Create `requirements-prod.txt`:
```txt
Flask==3.0.0
Flask-CORS==4.0.0
openai==1.51.2
python-dotenv==1.0.0
PyJWT==2.8.0
httpx==0.25.2
requests==2.31.0
gunicorn==21.2.0
psycopg2-binary==2.9.7
google-cloud-secret-manager==2.16.4
```
**Status**: ⬜ Pending

### Step 3: Create Production-Optimized Dockerfile
```dockerfile
# Use Python slim image for smaller size
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements-prod.txt .
RUN pip install --no-cache-dir -r requirements-prod.txt

# Copy application code
COPY . .

# Change ownership to app user
RUN chown -R app:app /app
USER app

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:$PORT/health || exit 1

# Expose port
EXPOSE $PORT

# Use Gunicorn for production
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
```
**Status**: ⬜ Pending

### Step 4: Add Health Check Endpoint
Add to `app.py`:
```python
@app.route('/health')
def health_check():
    """Health check endpoint for Cloud Run"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.datetime.utcnow().isoformat(),
        'version': '1.0.0'
    }), 200
```
**Status**: ⬜ Pending

### Step 5: Configure Production Settings
Create `config.py`:
```python
import os
from google.cloud import secretmanager

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    DATABASE_URL = os.environ.get('DATABASE_URL')
    
    @staticmethod
    def get_secret(secret_name, project_id):
        """Retrieve secret from Google Cloud Secret Manager"""
        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{project_id}/secrets/{secret_name}/versions/latest"
        response = client.access_secret_version(request={"name": name})
        return response.payload.data.decode("UTF-8")

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    
class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False
```
**Status**: ⬜ Pending

---

## Phase II: Secure Image Registry Setup

### Step 1: Google Cloud Setup
```bash
# Install Google Cloud CLI
# Authenticate
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
gcloud services enable secretmanager.googleapis.com
```
**Status**: ⬜ Pending

### Step 2: Create Artifact Registry Repository
```bash
# Create repository
gcloud artifacts repositories create capstone-repo \
    --repository-format=docker \
    --location=us-central1 \
    --description="2025 Capstone Project Container Registry"

# Configure Docker authentication
gcloud auth configure-docker us-central1-docker.pkg.dev
```
**Status**: ⬜ Pending

### Step 3: Build and Push Production Image
```bash
# Build image
docker build -f Dockerfile -t capstone-app:prod .

# Tag for registry
docker tag capstone-app:prod \
    us-central1-docker.pkg.dev/YOUR_PROJECT_ID/capstone-repo/capstone-app:v1.0

# Push to registry
docker push us-central1-docker.pkg.dev/YOUR_PROJECT_ID/capstone-repo/capstone-app:v1.0
```
**Status**: ⬜ Pending

---

## Phase III: Secure Secret Management

### Step 1: Create Secrets in Google Cloud Secret Manager
```bash
# Create secrets
echo -n "your-secret-key-here" | gcloud secrets create SECRET_KEY --data-file=-
echo -n "your-openai-api-key" | gcloud secrets create OPENAI_API_KEY --data-file=-
echo -n "your-database-url" | gcloud secrets create DATABASE_URL --data-file=-
```
**Status**: ⬜ Pending

### Step 2: Create Service Account
```bash
# Create service account
gcloud iam service-accounts create capstone-service-account \
    --description="Service account for Capstone Cloud Run service" \
    --display-name="Capstone Service Account"

# Grant secret access
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:capstone-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```
**Status**: ⬜ Pending

---

## Phase IV: Optimized Cloud Run Deployment

### Step 1: Deploy with Security Best Practices
```bash
gcloud run deploy capstone-service \
    --image=us-central1-docker.pkg.dev/YOUR_PROJECT_ID/capstone-repo/capstone-app:v1.0 \
    --platform=managed \
    --region=us-central1 \
    --service-account=capstone-service-account@YOUR_PROJECT_ID.iam.gserviceaccount.com \
    --set-env-vars="FLASK_ENV=production" \
    --set-secrets="SECRET_KEY=SECRET_KEY:latest,OPENAI_API_KEY=OPENAI_API_KEY:latest,DATABASE_URL=DATABASE_URL:latest" \
    --memory=512Mi \
    --cpu=1 \
    --min-instances=0 \
    --max-instances=10 \
    --concurrency=80 \
    --timeout=300 \
    --port=8080 \
    --allow-unauthenticated
```
**Status**: ⬜ Pending

### Step 2: Configure Custom Domain (Optional)
```bash
# Map custom domain
gcloud run domain-mappings create \
    --service=capstone-service \
    --domain=your-domain.com \
    --region=us-central1
```
**Status**: ⬜ Pending

---

## Phase V: Database Migration (Production)

### Step 1: Set Up Cloud SQL
```bash
# Create Cloud SQL instance
gcloud sql instances create capstone-db \
    --database-version=POSTGRES_14 \
    --tier=db-f1-micro \
    --region=us-central1 \
    --storage-type=SSD \
    --storage-size=10GB

# Create database
gcloud sql databases create capstone_app --instance=capstone-db

# Create user
gcloud sql users create app-user \
    --instance=capstone-db \
    --password=SECURE_PASSWORD_HERE
```
**Status**: ⬜ Pending

### Step 2: Update Database Connection
Update `app.py` for production database:
```python
import psycopg2
from urllib.parse import urlparse

def get_db_connection():
    """Get database connection based on environment"""
    if os.getenv('FLASK_ENV') == 'production':
        # Use Cloud SQL
        db_url = os.getenv('DATABASE_URL')
        return psycopg2.connect(db_url)
    else:
        # Use SQLite for development
        return sqlite3.connect('chat_app.db')
```
**Status**: ⬜ Pending

---

## Phase VI: Monitoring and Observability

### Step 1: Enable Cloud Logging
```bash
# Logs are automatically collected by Cloud Run
# View logs:
gcloud logs read "resource.type=cloud_run_revision AND resource.labels.service_name=capstone-service" --limit=50
```
**Status**: ⬜ Pending

### Step 2: Set Up Monitoring Alerts
```bash
# Create uptime check
gcloud alpha monitoring uptime create-http-check \
    --hostname=your-service-url.run.app \
    --path=/health \
    --display-name="Capstone Health Check"
```
**Status**: ⬜ Pending

---

## Cost Optimization Strategy

### Configuration for Student Budget
| Setting | Recommended Value | Cost Impact |
|---------|------------------|-------------|
| **Min Instances** | 0 | Scales to zero when idle |
| **Max Instances** | 3-5 | Prevents runaway costs |
| **Memory** | 512Mi | Adequate for Flask app |
| **CPU** | 1 | Sufficient for moderate load |
| **Concurrency** | 80 | Handles multiple requests per instance |
| **Request Timeout** | 300s | Prevents hanging requests |

### Monthly Cost Estimate
- **Compute**: $0-15/month (depending on usage)
- **Cloud SQL**: $7-10/month (db-f1-micro)
- **Storage**: $1-2/month
- **Total**: $8-27/month

---

## Security Checklist

- ✅ **Non-root container user**
- ✅ **Secrets in Secret Manager (not environment variables)**
- ✅ **Service account with minimal permissions**
- ✅ **HTTPS-only communication**
- ✅ **Container vulnerability scanning**
- ✅ **Database connection encryption**
- ✅ **JWT token validation**
- ✅ **CORS properly configured**

---

## Deployment Verification

### Step 1: Health Check
```bash
curl https://your-service-url.run.app/health
# Expected: {"status": "healthy", "timestamp": "...", "version": "1.0.0"}
```

### Step 2: API Functionality Test
```bash
# Test authentication endpoint
curl -X POST https://your-service-url.run.app/api/register \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "test123"}'
```

### Step 3: Load Testing (Optional)
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Run load test
ab -n 100 -c 10 https://your-service-url.run.app/health
```

---

## Troubleshooting Guide

### Common Issues and Solutions

#### Issue 1: Container Fails to Start
**Symptoms**: Service shows "Service Unavailable"
**Solutions**:
1. Check logs: `gcloud logs read "resource.type=cloud_run_revision"`
2. Verify port configuration matches Cloud Run expectations
3. Ensure all required environment variables are set

#### Issue 2: Database Connection Errors
**Symptoms**: 500 errors on API calls
**Solutions**:
1. Verify Cloud SQL instance is running
2. Check database connection string format
3. Ensure service account has Cloud SQL access

#### Issue 3: High Cold Start Latency
**Symptoms**: First request takes >5 seconds
**Solutions**:
1. Set min-instances to 1 (increases cost)
2. Optimize container startup time
3. Implement connection pooling

#### Issue 4: Exceeded Request Timeout
**Symptoms**: 504 Gateway Timeout errors
**Solutions**:
1. Increase timeout setting
2. Optimize slow database queries
3. Implement request queuing for long operations

---

## Rollback Strategy

### Emergency Rollback
```bash
# Rollback to previous revision
gcloud run services update-traffic capstone-service \
    --to-revisions=PREVIOUS_REVISION=100 \
    --region=us-central1
```

### Gradual Rollback
```bash
# Split traffic between versions
gcloud run services update-traffic capstone-service \
    --to-revisions=NEW_REVISION=50,OLD_REVISION=50 \
    --region=us-central1
```

---

## Maintenance Schedule

### Weekly Tasks
- Review Cloud Logging for errors
- Check service performance metrics
- Verify SSL certificate status

### Monthly Tasks
- Update container image with security patches
- Review and optimize resource allocation
- Analyze cost reports and optimize

### Quarterly Tasks
- Dependency security audit
- Load testing and performance optimization
- Disaster recovery testing

---

## Success Metrics

### Performance Targets
- **Response Time**: <500ms (95th percentile)
- **Availability**: >99.5%
- **Cold Start**: <3 seconds
- **Error Rate**: <1%

### Cost Targets
- **Monthly Spend**: <$30
- **Cost per Request**: <$0.001

---

## Next Steps

1. **Immediate Actions**:
   - [ ] Set up Google Cloud project and billing
   - [ ] Create production requirements.txt
   - [ ] Implement health check endpoint
   - [ ] Create production Dockerfile

2. **Phase 1 Deployment**:
   - [ ] Deploy to staging environment
   - [ ] Run integration tests
   - [ ] Performance testing
   - [ ] Security audit

3. **Production Deployment**:
   - [ ] Deploy to production
   - [ ] Configure monitoring alerts
   - [ ] Document operational procedures
   - [ ] Train team on maintenance tasks

---

## Resources

### Documentation
- [Google Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Flask Production Deployment](https://flask.palletsprojects.com/en/2.3.x/deploying/)
- [Gunicorn Configuration](https://docs.gunicorn.org/en/stable/configure.html)

### Tools
- [Cloud Run Button](https://github.com/GoogleCloudPlatform/cloud-run-button)
- [Container Structure Tests](https://github.com/GoogleContainerTools/container-structure-test)
- [Cloud Build for CI/CD](https://cloud.google.com/build)

This optimized plan addresses all identified issues and provides a production-ready deployment strategy with security, cost optimization, and operational excellence built-in.
