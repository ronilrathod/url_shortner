## TinyURL — Serverless URL Shortener on AWS

A **production-style, auto-scaling URL shortener** built using modern AWS serverless architecture and Infrastructure-as-Code.  
This project demonstrates backend scalability, clean system design, cloud cost control, and a typed frontend consuming a real API.

---

## Features

- Shortens long URLs into Base62 codes (e.g. `/yy66K3HU`)
- Fast redirects using \(O(1)\) key lookups
- Fully serverless and auto-scaling backend
- Time-to-live (TTL) expiry for links
- Collision-safe code generation
- Infrastructure-as-Code with AWS CDK
- Typed React + Vite frontend
- Clean deploy / destroy lifecycle to avoid cloud costs

---

## Architecture Overview

### Backend (auto-scaling)

- **API Gateway (HTTP API)**: routing + throttling
- **AWS Lambda (Python)**:
  - `POST /api/shorten` → creates short URLs
  - `GET /{code}` → redirects to original URL
- **DynamoDB (On-Demand)**: stores `{ shortCode → longUrl }` mappings with TTL enabled

All backend components scale automatically with traffic — **no servers to manage**.

### Frontend

- **React + Vite (TypeScript)**
- Calls backend API to create short links
- Displays shortened URL with copy-to-clipboard
- Clean, minimal UI for demonstration

### Infrastructure

**AWS CDK (Python)** provisions all cloud resources:

- API Gateway
- Lambda functions
- DynamoDB table
- IAM permissions

The entire stack can be created or destroyed with one command.

---

## Request Flow

### Create short URL

```text
Client
  → API Gateway
  → Lambda (shorten)
  → DynamoDB (conditional put)
```

### Redirect

```text
Browser
  → API Gateway
  → Lambda (redirect)
  → DynamoDB (get item)
  → 302 Redirect
```

---

## Code Generation Strategy

- Random **Base62** codes (`0-9a-zA-Z`)
- Default length: **8 characters**
- ~218 trillion possible combinations \(\(62^8\)\)
- Uses DynamoDB **conditional writes** to safely handle rare collisions
- No global counters → better for serverless scaling

---

## Project Structure

```text
.
├── frontend/                   # React + Vite (TypeScript)
│   ├── src/
│   │   ├── api.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   └── .env.local              # local frontend config (not committed)
│
├── infra/                      # AWS CDK (Python)
│   ├── app.py
│   ├── cdk.json
│   ├── requirements.txt
│   ├── stacks/
│   │   └── tinyurl_stack.py
│   └── lambda_src/
│       ├── common/
│       ├── shorten/
│       └── redirect/
│
├── .env                        # AWS credentials (ignored)
├── .gitignore
└── README.md
```

---

## Local Development

### Prerequisites

- Node.js 18+
- Python 3.10+
- AWS account
- AWS CDK CLI

### Backend (AWS)

Load AWS credentials (from `.env`):

```powershell
.\load-aws-env.ps1
```

Deploy infrastructure:

```powershell
cd infra
.venv\Scripts\Activate.ps1
cdk deploy
```

CDK will output an API URL like:

```text
https://xxxx.execute-api.ap-southeast-2.amazonaws.com
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Create `frontend/.env.local`:

```text
VITE_API_BASE_URL=https://<your-api-url>
```

Restart the dev server after setting env vars.

---

## Testing the API

### Create a short URL

```powershell
Invoke-RestMethod `
  -Method POST `
  -Uri https://<api-url>/api/shorten `
  -Headers @{ "Content-Type" = "application/json" } `
  -Body '{"longUrl":"https://some.url","ttlDays":30}'
```

### Test redirect

Open in browser:

```text
https://<api-url>/<code>
```

---

## Cost Control

This project is designed to avoid idle cloud costs.

Stop everything:

```powershell
cd infra
cdk destroy
```

- Deletes API Gateway, Lambdas, DynamoDB, IAM roles
- Leaves CDK bootstrap resources (near-zero cost)

---

## Scalability Considerations

- Stateless Lambdas → horizontal scaling
- DynamoDB On-Demand → automatic throughput scaling
- No shared counters or bottlenecks
- TTL prevents unbounded data growth

Easy extensions:

- CloudFront caching
- Custom domain
- Redis hot cache
- Analytics pipeline

---

## What This Project Demonstrates

- Serverless system design
- AWS Lambda, API Gateway, DynamoDB
- Infrastructure-as-Code (AWS CDK)
- Scalable ID generation strategies
- Cost-aware cloud development
- Typed frontend consuming real APIs
- Clean project structure and lifecycle management

---

## Possible Extensions

- Custom domain + CloudFront for true short URLs
- Click analytics & dashboards
- Rate limiting & abuse protection
- Authenticated user accounts
- QR code generation

---

## Author

Built as a resume and learning project to demonstrate real-world cloud engineering practices and scalable backend design.

