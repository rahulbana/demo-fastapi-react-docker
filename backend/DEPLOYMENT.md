# Production Deployment Guide

## Overview

This guide covers deploying the FastAPI application to production environments.

## Pre-Deployment Checklist

### Security

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Update database credentials
- [ ] Configure HTTPS/SSL certificates
- [ ] Set up firewall rules
- [ ] Enable database backups
- [ ] Review and restrict CORS origins
- [ ] Enable rate limiting
- [ ] Set up monitoring and logging

### Configuration

- [ ] Update `.env` with production values
- [ ] Configure database URL
- [ ] Set `DB_ECHO=False`
- [ ] Update `BACKEND_CORS_ORIGINS`
- [ ] Configure API version string
- [ ] Set up environment variables via secrets manager

### Database

- [ ] PostgreSQL 12+ installed/running
- [ ] Backups configured
- [ ] Connection pooling configured
- [ ] Replication/HA set up (if needed)

## Environment Setup

### 1. Generate Secure Secret Key

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
# Output: Example value like "hVK3Y_mYz-dXc5aB2qJ8pL9r0sT1uV2wX3yZ4aB5cD6e"
```

### 2. Create Production `.env` File

```bash
# Production environment variables
PROJECT_NAME=FastAPI Production API
VERSION=1.0.0

# SECURITY - Use generated secret key!
SECRET_KEY=<your-generated-secret-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# DATABASE
DATABASE_URL=postgresql://username:strong_password@db.example.com:5432/fastapi_db
DB_ECHO=False

# CORS - Update with your domain
BACKEND_CORS_ORIGINS=["https://yourdomain.com","https://www.yourdomain.com"]

# API
API_V1_STR=/api/v1
```

## Docker Deployment

### Option 1: Docker with Docker Compose

```bash
# 1. Build image
docker-compose build

# 2. Set environment variables
export DB_PASSWORD="strong_secure_password"
export SECRET_KEY="your_generated_secret_key"

# 3. Deploy
docker-compose up -d

# 4. Initialize database
docker exec fastapi_app python -m app.init_db

# 5. Verify
docker-compose ps
curl http://localhost:8000/health
```

### Option 2: Docker with External PostgreSQL

```yaml
version: '3.8'

services:
  fastapi-app:
    image: fastapi-app:latest
    container_name: fastapi_app
    restart: always
    environment:
      DATABASE_URL: postgresql://user:password@external-db.com:5432/db
      SECRET_KEY: your_secret_key
    ports:
      - "8000:8000"
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

## Cloud Platform Deployments

### AWS EC2 + RDS

```bash
# 1. Launch EC2 instance (Ubuntu 22.04 LTS)
# 2. Create RDS PostgreSQL database
# 3. SSH into instance

# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo usermod -aG docker ubuntu

# Clone repository
git clone <your-repo>
cd backend

# Create .env with RDS connection
echo 'DATABASE_URL=postgresql://user:password@your-rds-endpoint.amazonaws.com:5432/fastapi_db' >> .env
echo 'SECRET_KEY=your_secret_key' >> .env

# Deploy
docker-compose up -d
docker exec fastapi_app python -m app.init_db
```

### Render.com

```yaml
# render.yaml
services:
  - type: web
    name: fastapi-app
    env: python
    plan: standard
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: fastapi-db
          property: connectionString
      - key: SECRET_KEY
        sync: false

databases:
  - name: fastapi-db
    databaseName: fastapi_db
    user: postgres
    plan: standard
```

### DigitalOcean App Platform

1. Connect GitHub repository
2. Create `.do/app.yaml`:

```yaml
name: fastapi-app

services:
  - name: api
    github:
      repo: your-username/repo
      branch: main
    build_command: pip install -r requirements.txt
    run_command: uvicorn main:app --host 0.0.0.0 --port $PORT
    http_port: 8000
    envs:
      - key: DATABASE_URL
        scope: RUN_AND_BUILD_TIME
        value: ${db.connection_string}

databases:
  - name: db
    engine: PG
    production: true
```

### Google Cloud Run

```bash
# 1. Create Cloud SQL PostgreSQL instance
gcloud sql instances create fastapi-db \
  --database-version POSTGRES_15 \
  --tier db-f1-micro \
  --region us-central1

# 2. Create database user
gcloud sql users create fastapi-user \
  --instance fastapi-db \
  --password

# 3. Create database
gcloud sql databases create fastapi_db \
  --instance fastapi-db

# 4. Get Cloud SQL Proxy
./cloud_sql_proxy -instances \
  PROJECT_ID:us-central1:fastapi-db=tcp:5432 &

# 5. Build and deploy
gcloud builds submit --tag gcr.io/PROJECT_ID/fastapi-app
gcloud run deploy fastapi-app \
  --image gcr.io/PROJECT_ID/fastapi-app \
  --platform managed \
  --region us-central1 \
  --set-env-vars DATABASE_URL="postgresql://..." \
  --allow-unauthenticated
```

## Reverse Proxy Setup (Nginx)

```nginx
upstream fastapi {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL/TLS Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Proxy settings
    location / {
        proxy_pass http://fastapi;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
    }

    # Rate limiting
    location /api/v1/auth/login {
        limit_req zone=login burst=5 nodelay;
        proxy_pass http://fastapi;
    }
}

# Rate limiting configuration
limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;
```

## Systemd Service (Linux)

Create `/etc/systemd/system/fastapi.service`:

```ini
[Unit]
Description=FastAPI Application
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=notify
User=fastapi
WorkingDirectory=/opt/fastapi
EnvironmentFile=/opt/fastapi/.env
ExecStart=/opt/fastapi/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
ExecReload=/bin/kill -HUP $MAINPID
KillMode=process
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Setup:

```bash
sudo systemctl enable fastapi
sudo systemctl start fastapi
sudo systemctl status fastapi
```

## Database Management

### Backup Strategy

```bash
# Daily backup
0 2 * * * pg_dump postgresql://user:pass@db.com/fastapi_db | gzip > /backups/fastapi_db_$(date +\%Y\%m\%d).sql.gz

# Upload to S3
0 3 * * * aws s3 cp /backups/fastapi_db_*.sql.gz s3://my-backups/fastapi/
```

### Connection Pooling (PgBouncer)

```ini
[databases]
fastapi_db = host=localhost port=5432 dbname=fastapi_db user=postgres password=pass

[pgbouncer]
pool_mode = transaction
max_db_connections = 100
max_client_conn = 1000
default_pool_size = 25
```

## Monitoring & Logging

### Structured Logging

```python
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            'timestamp': self.formatTime(record),
            'level': record.levelname,
            'message': record.getMessage(),
            'module': record.module,
        }
        return json.dumps(log_data)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger = logging.getLogger()
logger.addHandler(handler)
```

### Health Checks

```bash
# Service availability
curl -f http://localhost:8000/health || exit 1

# Database connectivity
curl -f http://localhost:8000/api/v1/auth/me -H "Authorization: Bearer token" || exit 1

# Response time
time curl http://localhost:8000/health
```

### Metrics Collection

Use Prometheus + Grafana for metrics:

```python
from prometheus_client import Counter, Histogram
from fastapi import FastAPI
from prometheus_client import make_asgi_app

app = FastAPI()

# Add Prometheus ASGI app
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Custom metrics
request_count = Counter('fastapi_requests_total', 'Total requests')
request_duration = Histogram('fastapi_request_duration_seconds', 'Request duration')
```

## Maintenance

### Regular Tasks

- [ ] Monitor logs for errors
- [ ] Review and cleanup old data
- [ ] Test backup/restore procedures
- [ ] Update dependencies monthly
- [ ] Review security patches
- [ ] Monitor database size and performance
- [ ] Check certificate expiration dates

### Rolling Updates

```bash
# Zero-downtime deployment
docker-compose pull
docker-compose up -d --no-deps --build fastapi-app

# Verify
curl http://localhost:8000/health
```

## Troubleshooting

### Database Connection Issues

```bash
# Test connection
psql "postgresql://user:pass@host:5432/dbname"

# Check PostgreSQL logs
docker logs postgres-db

# Verify credentials in .env
cat .env | grep DATABASE_URL
```

### Application Errors

```bash
# Check logs
docker logs -f fastapi_app

# SSH into container
docker exec -it fastapi_app bash

# Check database
python -c "from app.database import SessionLocal; db = SessionLocal(); print(db.query(User).count())"
```

### Performance Issues

```bash
# Check slow queries
SET log_min_statement_duration = 1000; -- Log queries > 1 second

# Monitor connections
SELECT count(*) FROM pg_stat_activity;

# Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) 
FROM pg_tables 
WHERE schemaname != 'pg_catalog' 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

## Security Hardening

```bash
# Fail2ban for SSH
sudo apt-get install fail2ban
sudo systemctl enable fail2ban

# UFW Firewall
sudo ufw enable
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Keep system updated
sudo apt-get update && sudo apt-get upgrade -y

# Rotate logs
sudo logrotate -f /etc/logrotate.conf
```

## Support

For deployment issues:
1. Check logs: `docker logs -f fastapi_app`
2. Verify configuration: `cat .env`
3. Test database connectivity
4. Review deployment guide above
5. Check firewall/security group rules
