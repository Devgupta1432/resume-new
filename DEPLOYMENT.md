# Deployment Guide

This guide covers deploying the Agentic AI Resume Screening Platform to production.

## Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Environment variables configured
- [ ] API keys secured
- [ ] Documentation updated
- [ ] Code reviewed
- [ ] Performance validated

## Backend Deployment

### Option 1: Standalone Server (Linux/Unix)

1. **Prepare Environment**
   ```bash
   # SSH into server
   ssh user@server.com
   
   # Clone repository
   git clone <repo-url>
   cd resume-screening-platform/backend
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   pip install gunicorn
   ```

2. **Configure Production Settings**
   ```bash
   # Edit .env for production
   export OPENAI_API_KEY=<production-key>
   export DEBUG=False
   export API_HOST=0.0.0.0
   export API_PORT=8000
   ```

3. **Run with Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
   ```

4. **Configure Supervisor (Auto-restart)**
   ```
   # /etc/supervisor/conf.d/resume-api.conf
   [program:resume-api]
   directory=/home/user/resume-screening-platform/backend
   command=/home/user/resume-screening-platform/backend/venv/bin/gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
   user=www-data
   autostart=true
   autorestart=true
   redirect_stderr=true
   stdout_logfile=/var/log/resume-api.log
   ```

### Option 2: Docker Deployment

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   RUN pip install gunicorn
   
   COPY app ./app
   
   ENV PYTHONUNBUFFERED=1
   
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app.main:app"]
   ```

2. **Create .dockerignore**
   ```
   .git
   .gitignore
   __pycache__
   *.pyc
   .env
   venv/
   .pytest_cache
   ```

3. **Build and Run**
   ```bash
   docker build -t resume-api:latest .
   docker run -d -p 8000:8000 --env-file .env resume-api:latest
   ```

### Option 3: Heroku Deployment

1. **Create Procfile**
   ```
   web: gunicorn -w 4 -b 0.0.0.0:$PORT app.main:app
   ```

2. **Create runtime.txt**
   ```
   python-3.11.0
   ```

3. **Deploy**
   ```bash
   heroku login
   heroku create resume-screening-api
   heroku config:set OPENAI_API_KEY=<key>
   git push heroku main
   ```

## Frontend Deployment

### Option 1: Static Hosting (Vercel)

1. **Build Production Bundle**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy to Vercel**
   ```bash
   npm install -g vercel
   vercel
   ```

3. **Configure Environment**
   - Set backend API URL in deployment settings
   - Update `services/api.js` with production backend URL

### Option 2: Static Hosting (Netlify)

1. **Build Production Bundle**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy**
   ```bash
   npm install -g netlify-cli
   netlify deploy --prod --dir=dist
   ```

### Option 3: Traditional Web Server (Nginx)

1. **Build Production Bundle**
   ```bash
   cd frontend
   npm run build
   ```

2. **Configure Nginx**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           root /var/www/resume-frontend/dist;
           index index.html;
           try_files $uri /index.html;
       }
       
       location /api/ {
           proxy_pass http://backend-api:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **Copy Built Files**
   ```bash
   sudo cp -r dist/* /var/www/resume-frontend/
   ```

## Environment Configuration

### Production Environment Variables

**Backend (.env)**
```env
# LLM Configuration
LLM_PROVIDER=openai_compatible
OPENAI_BASE_URL=https://openai.generative.engine.capgemini.com/v1
OPENAI_MODEL=claude-sonnet-4-5-20250929
OPENAI_API_KEY=<production-key>

# Server Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# Memory Configuration
MAX_SHORT_TERM_MEMORY=100
MAX_EPISODIC_MEMORY=1000
MAX_SEMANTIC_MEMORY=500
MAX_TAXONOMIC_MEMORY=300
MAX_PROCEDURAL_MEMORY=200

# Security
CORS_ORIGINS=["https://yourdomain.com"]
```

**Frontend (vite.config.js)**
```javascript
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
  build: {
    outDir: 'dist',
    sourcemap: false, // Disable in production
  },
})
```

## SSL/TLS Configuration

### Nginx with Let's Encrypt

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d yourdomain.com

# Auto-renew
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### Update Nginx Config
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # ... rest of config
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

## Monitoring and Logging

### Application Logging

**Backend Logging Configuration**
```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

### System Monitoring

```bash
# Monitor API health
curl -s http://localhost:8000/health | jq .

# Check resource usage
top
free -h
df -h

# View application logs
tail -f /var/log/resume-api.log
```

### Error Tracking (Optional)

```python
# Add error tracking service (e.g., Sentry)
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://your-sentry-dsn@sentry.io/project-id",
    integrations=[FastApiIntegration()],
    traces_sample_rate=0.1,
)
```

## Database Setup (Future)

When moving to persistent storage:

### PostgreSQL Setup

```sql
-- Create database
CREATE DATABASE resume_db;

-- Create tables
CREATE TABLE screening_results (
    id SERIAL PRIMARY KEY,
    candidate_id INT,
    job_id INT,
    score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add more tables as needed
```

### SQLite Setup

```python
# In backend/app/models/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./resume_screening.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
```

## Performance Optimization

### Backend Optimization

1. **Enable Caching**
   ```python
   from fastapi_cache2 import FastAPICache2
   from fastapi_cache2.backends.redis import RedisBackend
   
   # Initialize cache
   await FastAPICache2.init(RedisBackend(redis), prefix="fastapi-cache")
   ```

2. **Connection Pooling**
   ```python
   # For database connections
   engine = create_engine(
       DATABASE_URL,
       poolclass=NullPool,  # For serverless
       # or
       pool_size=20,
       max_overflow=10,  # For regular servers
   )
   ```

3. **Request Optimization**
   ```python
   # Compress responses
   from fastapi.middleware.gzip import GZIPMiddleware
   app.add_middleware(GZIPMiddleware, minimum_size=1000)
   ```

### Frontend Optimization

1. **Code Splitting**
   ```javascript
   // Routes with lazy loading
   const Dashboard = lazy(() => import('./pages/Dashboard'))
   const ResumeScreening = lazy(() => import('./pages/ResumeScreening'))
   ```

2. **Image Optimization**
   - Use WebP format
   - Optimize sizes for different devices

3. **Bundle Analysis**
   ```bash
   npm run build -- --analyze
   ```

## Scaling Considerations

### Horizontal Scaling

1. **Multiple Backend Instances**
   - Use load balancer (Nginx, HAProxy)
   - Coordinate state through shared memory/database

2. **Frontend CDN**
   - CloudFlare, Cloudflare, or AWS CloudFront
   - Cache static assets

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Optimize database queries
- Implement caching strategies

## Backup and Recovery

```bash
# Backup memory data
cp -r backend/memory_data backup/memory_$(date +%Y%m%d).tar.gz

# Backup configuration
cp backend/.env backup/.env.backup

# Automated backup (cron)
# Add to crontab:
# 0 2 * * * /path/to/backup-script.sh
```

## Rollback Procedure

```bash
# Keep previous deployment
git tag production-v1.0

# If issues arise
git checkout production-v1.0
# Redeploy previous version

# Or with Docker
docker pull resume-api:v1.0
docker run -d -p 8000:8000 resume-api:v1.0
```

## Security Hardening

1. **Firewall Rules**
   - Only allow necessary ports (80, 443, 22)
   - Restrict SSH access

2. **API Security**
   - Rate limiting
   - Authentication (JWT)
   - Input validation

3. **Secrets Management**
   - Use environment variables
   - Consider HashiCorp Vault
   - Never commit secrets

4. **Dependencies**
   - Regular security updates
   - `pip audit` for vulnerabilities
   - `npm audit` for frontend

## Monitoring Dashboard

Recommended tools:
- **Application Monitoring**: New Relic, DataDog
- **Error Tracking**: Sentry
- **Logging**: ELK Stack, Loki
- **Metrics**: Prometheus, Grafana

## Maintenance Schedule

- Weekly: Check logs and alerts
- Monthly: Review performance metrics
- Quarterly: Security updates and dependency patches
- Annually: Major version updates and feature releases

## Support and Documentation

- Maintain runbooks for common tasks
- Document API endpoints and usage
- Create troubleshooting guides
- Keep deployment guide updated
