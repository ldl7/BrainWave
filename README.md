# AI Tutor - SAT Prep Application

An AI-powered tutoring application for SAT preparation with parent progress monitoring.

## Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API key

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/ldl7/2025_capstone.git
   cd 2025_capstone
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env` and add your keys**
   ```
   OPENAI_API_KEY=sk-your-openai-api-key-here
   SECRET_KEY=your-secret-key-for-jwt-tokens
   ```

4. **Build and run with Docker**
   ```bash
   docker-compose up --build -d
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

## Features

- **Student Mode**: Take SAT practice tests, get AI-powered explanations
- **Parent Mode**: Link to student accounts and monitor progress
- **Progress Tracking**: View performance across all SAT subjects
- **Animated Dashboards**: Visual progress gauges for each subject

## Project Structure

```
├── app.py                 # Flask backend
├── frontend/              # React frontend
├── sat_questions.json     # SAT question bank
├── Math/                  # Math question PDFs
├── Reading and Writing/   # Reading question PDFs
├── docker-compose.yml     # Docker configuration
├── Dockerfile.backend     # Backend Docker image
├── Dockerfile.frontend    # Frontend Docker image
└── .env.example          # Environment template
```

## Troubleshooting

### "user_type column does not exist"
The database schema has been updated. Delete your local database and restart:
```bash
docker-compose down -v
docker-compose up --build -d
```

### Network errors
Ensure both containers are running:
```bash
docker-compose ps
```

## Development

The backend runs in debug mode with hot-reload. Frontend changes require a container rebuild:
```bash
docker-compose build --no-cache frontend
docker-compose up -d
```
