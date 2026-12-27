# Task Manager

Flask app deployed to Azure with two CI/CD pipelines.

**Features:** login, task management, dashboard, clear completed tasks
**Tools:** Python, Flask, SQLite, pytest, Docker, Jenkins, GitHub Actions, Azure App Service

## Run locally (PowerShell)
    pip install -r requirements.txt
    $env:APP_PASSWORD="your-password"
    python -m flask --app app run

## Links
- App: https://task-manager-ayiza-ekdwckf6ezhsbycv.eastasia-01.azurewebsites.net/login
- Image: https://hub.docker.com/r/ayizaijaz977/task-manager

## System architecture
```mermaid
flowchart LR
  Dev[Developer] --> GH[GitHub]
  GH --> GA[GitHub Actions]
  GH --> J[Jenkins]
  GA --> DH[Docker Hub]
  J --> DH
  GA -->|deploy| AZ[Azure App Service]
  J -->|deploy| AZ
  DH -->|image| AZ
  User --> AZ
  AI[Application Insights] -->|availability test| AZ
```

## Jenkins pipeline
```mermaid
flowchart LR
  P[Poll GitHub] --> C[Checkout] --> I[Install] --> B[Build] --> T[Test] --> D[Docker build] --> U[Push image] --> A[Deploy] --> V[Verify]
```

## GitHub Actions pipeline
```mermaid
flowchart LR
  P[Push to main] --> T[test] --> D[docker: build and push] --> A[deploy with OIDC] --> V[verify]
```

## Limitation
The SQLite database is inside the container, so tasks are lost on redeployment.