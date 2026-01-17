# Serverless Deployment Plan for 2025 Capstone Project

## Overview
This document outlines the high-level steps to configure the 2025 Capstone project for serverless deployment on Google Cloud Run. The process involves containerization, image registry setup, and cloud deployment.

---

## Phase I: Containerization (Dockerization)

### Objective
Ensure the application is portable and ready for cloud deployment by containerizing it with Docker.

### Steps

#### 1. Install Docker
- **Action**: Install Docker Desktop or alternative (Podman)
- **Verification**: Run `docker --version` to confirm installation
- **Status**: ⬜ Pending

#### 2. Create Dockerfile
- **Action**: Create a `Dockerfile` in the project root directory
- **Purpose**: Define the container image build process
- **Status**: ⬜ Pending

#### 3. Define Image Build Steps
The Dockerfile must include the following essential steps:

- **Base Image**: Start with an appropriate base image (e.g., `python:3.11-slim` for Python applications)
- **Working Directory**: Create a working directory inside the container (e.g., `/app`)
- **Install Dependencies**: Install all required dependencies (e.g., `pip install -r requirements.txt`)
- **Copy Application Code**: Copy the entire application code into the container
- **Expose Port**: Expose the port the application runs on (e.g., `EXPOSE 5000`)
- **Run Application**: Define the command to start the application (e.g., `CMD ["python", "app.py"]`)

**Example Structure**:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

- **Status**: ⬜ Pending

#### 4. Build and Tag the Docker Image
- **Action**: Build the image locally using `docker build -t <image-name>:<tag> .`
- **Example**: `docker build -t 2025-capstone:v1.0 .`
- **Purpose**: Create a tagged image ready for registry upload
- **Status**: ⬜ Pending

#### 5. Local Testing (Optional)
- **Action**: Run the container locally to verify it works correctly
- **Command**: `docker run -p <local-port>:<container-port> <image-name>:<tag>`
- **Example**: `docker run -p 5000:5000 2025-capstone:v1.0`
- **Verification**: Access the application at `http://localhost:5000`
- **Status**: ⬜ Pending

---

## Phase II: Image Registry Setup

### Objective
Upload the container image to Google Cloud Artifact Registry for cloud deployment.

### Prerequisites
- Google Cloud account (create at [console.cloud.google.com](https://console.cloud.google.com))
- Project created in Google Cloud Console

### Steps

#### 1. Install Google Cloud Tools
- **Action**: Install the Google Cloud CLI (`gcloud`)
- **Download**: https://cloud.google.com/sdk/docs/install
- **Verification**: Run `gcloud --version` to confirm installation
- **Status**: ⬜ Pending

#### 2. Authenticate with Google Cloud
- **Action**: Authenticate your local machine with Google Cloud
- **Command**: `gcloud auth login`
- **Purpose**: Allow Docker to push images to Google Cloud registry
- **Status**: ⬜ Pending

#### 3. Create Artifact Registry Repository
- **Action**: Create a repository in Google Cloud Artifact Registry
- **Steps**:
  1. Go to Google Cloud Console → Artifact Registry
  2. Click "Create Repository"
  3. Set repository name (e.g., `capstone-repo`)
  4. Select region (e.g., `us-central1`)
  5. Select Docker as the format
  6. Click "Create"
- **Note**: Copy the repository URL (e.g., `us-central1-docker.pkg.dev/project-id/capstone-repo`)
- **Status**: ⬜ Pending

#### 4. Configure Docker Authentication
- **Action**: Configure Docker to authenticate with Google Cloud
- **Command**: `gcloud auth configure-docker us-central1-docker.pkg.dev`
- **Purpose**: Allow Docker to push images to the registry
- **Status**: ⬜ Pending

#### 5. Tag the Local Image
- **Action**: Tag your local Docker image with the registry namespace
- **Command**: `docker tag <local-image>:<tag> <registry-url>/<image-name>:<tag>`
- **Example**: `docker tag 2025-capstone:v1.0 us-central1-docker.pkg.dev/my-project/capstone-repo/2025-capstone:v1.0`
- **Purpose**: Prepare the image for upload to Google Cloud
- **Status**: ⬜ Pending

#### 6. Push the Image to Registry
- **Action**: Upload the tagged image to Google Cloud Artifact Registry
- **Command**: `docker push <registry-url>/<image-name>:<tag>`
- **Example**: `docker push us-central1-docker.pkg.dev/my-project/capstone-repo/2025-capstone:v1.0`
- **Verification**: Check Artifact Registry in Google Cloud Console to confirm upload
- **Status**: ⬜ Pending

---

## Phase III: Serverless Deployment via Google Cloud Run

### Objective
Deploy the containerized application as a serverless service on Google Cloud Run with automatic scaling and public access.

### Steps

#### 1. Create Cloud Run Service
- **Action**: Deploy the container image as a Cloud Run service
- **Steps**:
  1. Go to Google Cloud Console → Cloud Run
  2. Click "Create Service"
  3. Select "Deploy one revision from an existing container image"
  4. Choose the image from Artifact Registry (e.g., `us-central1-docker.pkg.dev/my-project/capstone-repo/2025-capstone:v1.0`)
  5. Enter a service name (e.g., `capstone-service`)
  6. Select region (e.g., `us-central1`)
  7. Click "Create"
- **Status**: ⬜ Pending

#### 2. Configure Public Access
- **Action**: Allow unauthenticated invocations to make the service publicly accessible
- **Steps**:
  1. After service creation, go to the service details page
  2. Click "Permissions" tab
  3. Click "Add Principal"
  4. Enter `allUsers` as the principal
  5. Assign the role `Cloud Run Invoker`
  6. Click "Save"
- **Purpose**: Enable public API access without authentication
- **Status**: ⬜ Pending

#### 3. Configure CPU and Scaling Management

##### Cold Start Trade-off
- **Default Behavior**: Serverless applications scale down to zero when not in use, saving costs
- **Trade-off**: Results in a cold start (latency of 4-5 seconds) on the first request after idle time
- **Decision**: Choose based on your application's requirements

##### Eliminate Cold Starts (Optional)
- **Action**: Configure CPU to be always allocated
- **Steps**:
  1. Go to Cloud Run service → Edit and Deploy New Revision
  2. Under "CPU allocation and pricing", select "CPU is always allocated"
  3. Review the cost impact
  4. Deploy
- **Trade-off**: Increases monthly cost but eliminates cold start latency
- **Status**: ⬜ Pending

##### Scaling Limits
- **Action**: Configure maximum auto-scaling instances
- **Steps**:
  1. Go to Cloud Run service → Edit and Deploy New Revision
  2. Under "Autoscaling", set maximum instances (e.g., 3 instead of 100)
  3. Deploy
- **Purpose**: Control costs and prevent unexpected scaling for non-viral traffic
- **Status**: ⬜ Pending

#### 4. Configure Container Resources
- **Action**: Adjust memory allocation for the container
- **Steps**:
  1. Go to Cloud Run service → Edit and Deploy New Revision
  2. Under "Memory", select appropriate allocation (e.g., 512 MB, 1 GB, 2 GB)
  3. Adjust CPU allocation if needed
  4. Deploy
- **Recommendation**: Start with 512 MB and increase if performance issues occur
- **Status**: ⬜ Pending

#### 5. Deploy the Service
- **Action**: Finalize and deploy the Cloud Run service
- **Verification**: After deployment, you will receive a public URL (e.g., `https://capstone-service-xxxxx.run.app`)
- **Testing**: Access the URL in a browser or via API to verify the application is running
- **Status**: ⬜ Pending

---

## Post-Deployment Configuration

### Environment Variables
- **Action**: Configure any required environment variables in Cloud Run
- **Steps**:
  1. Go to Cloud Run service → Edit and Deploy New Revision
  2. Under "Runtime settings", add environment variables
  3. Include any API keys, database URLs, or configuration values
  4. Deploy
- **Security Note**: Use Google Cloud Secret Manager for sensitive data instead of plain text environment variables
- **Status**: ⬜ Pending

### Monitoring and Logging
- **Action**: Set up monitoring and logging for the deployed service
- **Tools**: Use Google Cloud Logging and Cloud Monitoring
- **Purpose**: Track application performance, errors, and usage
- **Status**: ⬜ Pending

### Custom Domain (Optional)
- **Action**: Map a custom domain to your Cloud Run service
- **Steps**:
  1. Go to Cloud Run service → Manage Custom Domains
  2. Add your custom domain
  3. Follow DNS configuration instructions
- **Status**: ⬜ Pending

---

## Summary of Key Decisions

| Decision | Default | Alternative | Impact |
|----------|---------|-------------|--------|
| **Cold Start Handling** | Scale to zero (save cost) | Always allocate CPU | Cost vs. Latency |
| **Max Instances** | 100 | 3-10 (adjust as needed) | Cost control |
| **Memory Allocation** | 256 MB | 512 MB - 2 GB | Performance |
| **Public Access** | Unauthenticated | Authenticated | Security vs. Accessibility |

---

## Estimated Timeline
- **Phase I (Containerization)**: 1-2 hours
- **Phase II (Registry Setup)**: 30 minutes - 1 hour
- **Phase III (Cloud Deployment)**: 30 minutes - 1 hour
- **Total**: 2-4 hours

---

## Resources
- [Docker Documentation](https://docs.docker.com/)
- [Google Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Google Cloud Artifact Registry](https://cloud.google.com/artifact-registry/docs)
- [Google Cloud CLI Installation](https://cloud.google.com/sdk/docs/install)

---

## Next Steps
1. Review this plan with the team
2. Ensure all prerequisites are installed (Docker, Google Cloud CLI)
3. Create a Google Cloud project if not already done
4. Begin Phase I: Containerization
5. Track progress by updating the status of each step
