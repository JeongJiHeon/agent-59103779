# 배포 가이드 🚀

이 문서는 구글 캘린더 AI 에이전트를 프로덕션 환경에 배포하는 방법을 설명합니다.

## 목차

1. [사전 요구사항](#사전-요구사항)
2. [환경 설정](#환경-설정)
3. [Docker 배포](#docker-배포)
4. [클라우드 배포](#클라우드-배포)
5. [보안 설정](#보안-설정)
6. [모니터링](#모니터링)
7. [백업 및 복구](#백업-및-복구)

## 사전 요구사항

### 시스템 요구사항

- **CPU**: 2+ 코어
- **RAM**: 4GB+ (권장 8GB)
- **Storage**: 20GB+
- **OS**: Linux (Ubuntu 20.04+ 권장)

### 필수 소프트웨어

- Docker 20.10+
- Docker Compose 2.0+
- PostgreSQL 15+
- Python 3.9+

## 환경 설정

### 1. 프로덕션 환경 변수

`.env.production` 파일 생성:

```bash
# Application
APP_NAME="Google Calendar AI Agent"
APP_VERSION="1.0.0"
DEBUG=False
LOG_LEVEL=INFO

# Server
HOST=0.0.0.0
PORT=8000

# Database - 프로덕션 데이터베이스 URL 사용
DATABASE_URL=postgresql+asyncpg://prod_user:secure_password@db:5432/calendar_agent_prod
DB_ECHO=False

# JWT - 강력한 시크릿 키 생성
SECRET_KEY=<openssl rand -hex 32로 생성한 키>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# OpenAI
OPENAI_API_KEY=<your-production-openai-key>
OPENAI_MODEL=gpt-4-turbo-preview

# Vector Database
VECTOR_DB_TYPE=pinecone  # 프로덕션에서는 Pinecone 권장
PINECONE_API_KEY=<your-pinecone-key>
PINECONE_ENVIRONMENT=us-west1-gcp
PINECONE_INDEX_NAME=calendar-agent-prod

# Google Calendar
GOOGLE_CLIENT_ID=<your-production-client-id>
GOOGLE_CLIENT_SECRET=<your-production-client-secret>
GOOGLE_REDIRECT_URI=https://yourdomain.com/auth/google/callback

# CORS
CORS_ORIGINS=["https://yourdomain.com", "https://app.yourdomain.com"]

# LangChain (선택사항)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=<your-langchain-key>
LANGCHAIN_PROJECT=calendar-agent-production
```

### 2. 시크릿 키 생성

```bash
# JWT 시크릿 키 생성
openssl rand -hex 32

# 데이터베이스 비밀번호 생성
openssl rand -base64 32
```

## Docker 배포

### 1. Docker Compose 프로덕션 설정

`docker-compose.prod.yml` 생성:

```yaml
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: calendar-agent-app-prod
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://prod_user:${DB_PASSWORD}@db:5432/calendar_agent_prod
    env_file:
      - .env.production
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      db:
        condition: service_healthy
    restart: always
    networks:
      - calendar-agent-network
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G

  db:
    image: postgres:15-alpine
    container_name: calendar-agent-db-prod
    environment:
      - POSTGRES_USER=prod_user
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=calendar_agent_prod
    volumes:
      - postgres_data_prod:/var/lib/postgresql/data
      - ./backups:/backups
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U prod_user"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: always
    networks:
      - calendar-agent-network
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G

  nginx:
    image: nginx:alpine
    container_name: calendar-agent-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - app
    restart: always
    networks:
      - calendar-agent-network

volumes:
  postgres_data_prod:

networks:
  calendar-agent-network:
    driver: bridge
```

### 2. Nginx 설정

`nginx.conf` 생성:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream app {
        server app:8000;
    }

    server {
        listen 80;
        server_name yourdomain.com;

        # HTTPS로 리디렉션
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name yourdomain.com;

        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;

        # SSL 설정
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        # 보안 헤더
        add_header Strict-Transport-Security "max-age=31536000" always;
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;

        # 프록시 설정
        location / {
            proxy_pass http://app;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket 지원
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }

        # 정적 파일
        location /static {
            alias /app/static;
        }

        # 최대 업로드 크기
        client_max_body_size 10M;
    }
}
```

### 3. 배포 실행

```bash
# 환경 변수 설정
export DB_PASSWORD=$(openssl rand -base64 32)

# 빌드 및 실행
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d

# 로그 확인
docker-compose -f docker-compose.prod.yml logs -f

# 헬스 체크
curl http://localhost:8000/health
```

## 클라우드 배포

### AWS EC2

```bash
# 1. EC2 인스턴스 생성 (Ubuntu 20.04)
# 2. 보안 그룹 설정 (80, 443, 8000 포트)

# 3. SSH 접속
ssh -i your-key.pem ubuntu@your-ec2-ip

# 4. Docker 설치
sudo apt update
sudo apt install -y docker.io docker-compose
sudo usermod -aG docker ubuntu

# 5. 코드 배포
git clone <your-repo>
cd google-calendar-agent

# 6. 환경 설정 및 실행
cp .env.example .env.production
# .env.production 편집
docker-compose -f docker-compose.prod.yml up -d
```

### Google Cloud Platform (GCP)

```bash
# Cloud Run 배포
gcloud run deploy calendar-agent \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Kubernetes

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: calendar-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: calendar-agent
  template:
    metadata:
      labels:
        app: calendar-agent
    spec:
      containers:
      - name: app
        image: your-registry/calendar-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: calendar-agent-secrets
              key: database-url
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
```

## 보안 설정

### 1. SSL/TLS 인증서

```bash
# Let's Encrypt 사용
sudo apt install certbot
sudo certbot certonly --standalone -d yourdomain.com

# 인증서 복사
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ./ssl/
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ./ssl/
```

### 2. 방화벽 설정

```bash
# UFW 설정
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 3. 환경 변수 암호화

```bash
# 민감한 정보는 암호화하여 저장
# AWS Secrets Manager, HashiCorp Vault 등 사용 권장
```

## 모니터링

### 1. 로그 모니터링

```bash
# 애플리케이션 로그
docker-compose -f docker-compose.prod.yml logs -f app

# 데이터베이스 로그
docker-compose -f docker-compose.prod.yml logs -f db
```

### 2. 헬스 체크

```bash
# 정기적인 헬스 체크
*/5 * * * * curl -f http://localhost:8000/health || echo "Service down"
```

### 3. 성능 모니터링

- Prometheus + Grafana
- Datadog
- New Relic
- AWS CloudWatch

## 백업 및 복구

### 데이터베이스 백업

```bash
# 백업 스크립트 (backup.sh)
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker exec calendar-agent-db-prod pg_dump -U prod_user calendar_agent_prod > backups/backup_$DATE.sql
gzip backups/backup_$DATE.sql

# 오래된 백업 삭제 (30일 이상)
find backups/ -name "*.sql.gz" -mtime +30 -delete

# Crontab에 추가
0 2 * * * /path/to/backup.sh
```

### 복구

```bash
# 백업 복구
gunzip backups/backup_YYYYMMDD_HHMMSS.sql.gz
docker exec -i calendar-agent-db-prod psql -U prod_user calendar_agent_prod < backups/backup_YYYYMMDD_HHMMSS.sql
```

## 업데이트 및 롤백

### 무중단 업데이트

```bash
# 1. 새 버전 빌드
docker-compose -f docker-compose.prod.yml build

# 2. 스케일 업
docker-compose -f docker-compose.prod.yml up -d --scale app=2

# 3. 구 버전 제거
docker-compose -f docker-compose.prod.yml up -d --scale app=1
```

### 롤백

```bash
# 이전 버전으로 롤백
docker-compose -f docker-compose.prod.yml down
git checkout <previous-version>
docker-compose -f docker-compose.prod.yml up -d
```

## 체크리스트

배포 전 확인사항:

- [ ] 환경 변수 모두 설정
- [ ] 강력한 비밀번호 사용
- [ ] SSL 인증서 설정
- [ ] 방화벽 설정
- [ ] 백업 스크립트 설정
- [ ] 모니터링 설정
- [ ] 로그 로테이션 설정
- [ ] 헬스 체크 엔드포인트 확인
- [ ] CORS 설정 확인
- [ ] API 키 제한 설정
- [ ] 데이터베이스 마이그레이션 실행

## 문제 해결

### 일반적인 문제

1. **컨테이너가 시작되지 않음**
   ```bash
   docker-compose logs app
   ```

2. **데이터베이스 연결 실패**
   - 네트워크 설정 확인
   - DATABASE_URL 확인

3. **메모리 부족**
   - Docker 리소스 제한 증가
   - 스왑 메모리 활성화

## 지원

문제가 발생하면 이슈를 생성하거나 문의해주세요.
