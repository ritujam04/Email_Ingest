# Deployment Guide

## Development Environment (Local)

### Prerequisites Installation

#### Windows
```cmd
# Install Python 3.11
winget install Python.Python.3.11

# Install Node.js 20
winget install OpenJS.NodeJS.LTS

# Install Docker Desktop
winget install Docker.DockerDesktop

# Install PostgreSQL (if not using Docker)
winget install PostgreSQL.PostgreSQL.15
```

#### macOS
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install python@3.11 node@20 postgresql@15 redis docker
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install -y python3.11 python3-pip nodejs npm postgresql-15 redis-server docker.io docker-compose
```

### Quick Start (Windows)

1. **Clone the repository**
   ```cmd
   git clone <repository-url>
   cd SenAI
   ```

2. **Run the quick start script**
   ```cmd
   quickstart.bat
   ```

3. **Follow the prompts**
   - Add your Anthropic API key to `backend\.env`
   - Wait for Docker services to start
   - Knowledge base will be seeded automatically
   - Emails will be ingested

### Manual Setup

#### 1. Environment Configuration

```bash
# Copy environment template
cd backend
copy .env.example .env

# Edit .env and add your API key
notepad .env
```

Required variables:
```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/senai_crm
REDIS_URL=redis://localhost:6379/0
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

#### 2. Start Docker Services

```bash
# Start PostgreSQL + Redis
docker-compose up -d postgres redis

# Verify services are running
docker-compose ps
```

#### 3. Install Backend Dependencies

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux

pip install -r ..\requirements.txt
```

#### 4. Initialize Database

```bash
# Create tables
python -c "from db.models import Base; from sqlalchemy import create_engine; engine = create_engine('postgresql://postgres:password@localhost:5432/senai_crm'); Base.metadata.create_all(engine)"

# Enable pgvector extension (if not using Docker)
psql -U postgres -d senai_crm -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Seed knowledge base
python db\seed_kb.py --kb-dir ..\knowledge_base\
```

Expected output:
```
[pricing_policy.md]    → 8 chunks embedded ✓
[sla_policy.md]        → 6 chunks embedded ✓
...
Total: 41 chunks in vector store
HNSW index created for fast vector search
```

#### 5. Start Backend Server

```bash
# Development mode (with auto-reload)
uvicorn main:app --reload --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

#### 6. Install Frontend Dependencies

```bash
cd ..\frontend
npm install
```

#### 7. Start Frontend Server

```bash
# Development mode
npm run dev

# Production build
npm run build
npm run preview
```

#### 8. Run Email Simulation

```bash
cd ..\backend\scripts

# Full simulation (60 emails, 1/sec)
python simulate.py --file ..\..\email-data-advanced.json --speed 1

# Fast mode (10 emails/sec)
python simulate.py --file ..\..\email-data-advanced.json --speed 10

# Single thread
python simulate.py --thread thread_alice_pricing
```

## Production Deployment

### Option 1: Docker Compose (Recommended for Small-Medium Scale)

#### 1. Prepare Production Environment

```bash
# Create production .env
cd backend
cp .env.example .env.production

# Edit with production values
nano .env.production
```

Production `.env.production`:
```env
ANTHROPIC_API_KEY=sk-ant-prod-key
DATABASE_URL=postgresql+asyncpg://senai:securepassword@postgres:5432/senai_crm
REDIS_URL=redis://redis:6379/0
SECRET_KEY=generate-secure-random-key-here
```

#### 2. Update docker-compose.yml for Production

```yaml
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_USER: senai
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: senai_crm
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always

  redis:
    image: redis:7-alpine
    restart: always

  backend:
    build: ./backend
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    restart: always

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=https://api.yourdomain.com
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - backend
      - frontend
    restart: always

volumes:
  postgres_data:
```

#### 3. Deploy

```bash
# Build and start all services
docker-compose -f docker-compose.prod.yml up -d --build

# Check logs
docker-compose logs -f backend

# Seed knowledge base
docker-compose exec backend python db/seed_kb.py --kb-dir /app/knowledge_base/
```

### Option 2: Kubernetes (Enterprise Scale)

#### 1. Create Kubernetes Manifests

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: senai-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: senai-backend
  template:
    metadata:
      labels:
        app: senai-backend
    spec:
      containers:
      - name: backend
        image: senai/backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: senai-secrets
              key: database-url
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: senai-secrets
              key: anthropic-key
```

#### 2. Deploy to Kubernetes

```bash
# Create secrets
kubectl create secret generic senai-secrets \
  --from-literal=database-url=postgresql+asyncpg://... \
  --from-literal=anthropic-key=sk-ant-...

# Deploy
kubectl apply -f k8s/

# Check status
kubectl get pods
kubectl logs -f deployment/senai-backend
```

### Option 3: Cloud Platforms

#### AWS Deployment

1. **Database**: RDS PostgreSQL with pgvector
2. **Cache**: ElastiCache Redis
3. **Backend**: ECS Fargate or EC2 Auto Scaling
4. **Frontend**: S3 + CloudFront
5. **Load Balancer**: Application Load Balancer

#### Google Cloud Platform

1. **Database**: Cloud SQL for PostgreSQL
2. **Cache**: Memorystore for Redis
3. **Backend**: Cloud Run or GKE
4. **Frontend**: Cloud Storage + Cloud CDN

#### Azure

1. **Database**: Azure Database for PostgreSQL
2. **Cache**: Azure Cache for Redis
3. **Backend**: Azure Container Instances or AKS
4. **Frontend**: Azure Static Web Apps

## Monitoring & Observability

### Application Metrics

```python
# Add to main.py
from prometheus_client import Counter, Histogram, make_asgi_app

email_processed = Counter('emails_processed_total', 'Total emails processed')
classification_time = Histogram('classification_duration_seconds', 'Time to classify email')

# Mount metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)
```

### Logging

```python
import logging
import structlog

logging.basicConfig(
    format="%(message)s",
    level=logging.INFO,
    handlers=[logging.StreamHandler()]
)

structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()
```

### Health Checks

```python
@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail="Database unavailable")
```

## Backup & Disaster Recovery

### Database Backups

```bash
# Automated daily backup
docker exec senai_postgres pg_dump -U postgres senai_crm > backup_$(date +%Y%m%d).sql

# Restore from backup
docker exec -i senai_postgres psql -U postgres senai_crm < backup_20240101.sql
```

### Knowledge Base Backup

```bash
# Export KB chunks
docker exec senai_postgres psql -U postgres senai_crm -c "COPY knowledge_base TO '/backup/kb.csv' CSV HEADER;"
```

## Scaling Strategies

### Vertical Scaling
- Increase container resources (CPU, memory)
- Upgrade database instance size
- Optimize queries and indexes

### Horizontal Scaling
- Multiple backend replicas behind load balancer
- Redis clustering for cache
- PostgreSQL read replicas
- Celery workers for async processing

### Performance Optimization
- Connection pooling (pgbouncer)
- CDN for frontend assets
- Redis caching for frequent queries
- Batch processing for bulk emails

## Security Checklist

- [ ] HTTPS/TLS encryption
- [ ] Environment variables for secrets
- [ ] Database connection encryption
- [ ] Rate limiting on API endpoints
- [ ] CORS configuration
- [ ] SQL injection prevention (parameterized queries)
- [ ] Input validation
- [ ] Regular dependency updates
- [ ] Security headers (HSTS, CSP)
- [ ] API authentication & authorization

## Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Find process using port 8000
netstat -ano | findstr :8000
# Kill process
taskkill /PID <pid> /F
```

#### Database Connection Failed
```bash
# Check PostgreSQL is running
docker-compose ps postgres
# View logs
docker-compose logs postgres
```

#### Frontend Can't Connect to Backend
- Check CORS settings in backend
- Verify proxy configuration in vite.config.js
- Check if backend is accessible: `curl http://localhost:8000/`

#### Embedding Model Download Fails
- Check internet connection
- Ensure sufficient disk space (~500MB)
- Try manual download:
  ```python
  from sentence_transformers import SentenceTransformer
  model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
  ```

## Performance Benchmarks

Expected performance metrics:
- **Email Ingestion**: 500+ emails/sec
- **Classification**: 1-2 sec per email
- **RAG Retrieval**: <50ms
- **Dashboard Load**: <200ms
- **Concurrent Users**: 100+

## Cost Estimation

### Cloud Hosting (AWS example)
- **RDS PostgreSQL** (db.t3.medium): $50/month
- **ElastiCache Redis** (cache.t3.micro): $15/month
- **ECS Fargate** (2 vCPU, 4GB): $60/month
- **S3 + CloudFront**: $10/month
- **Anthropic API** (100k tokens/day): $150/month

**Total**: ~$285/month for moderate usage

### Self-Hosted (VPS)
- **VPS** (4 CPU, 8GB RAM): $40-80/month
- **Backup storage**: $5/month
- **Anthropic API**: $150/month

**Total**: ~$195-235/month

## Support & Maintenance

### Regular Maintenance Tasks
1. Weekly database vacuum and analyze
2. Monthly dependency updates
3. Quarterly security audits
4. Regular backup testing
5. Log rotation and cleanup

### Monitoring Alerts
- Database connection failures
- High API error rates
- Classification confidence drops
- Disk space warnings
- Memory usage spikes
