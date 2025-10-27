version: '3.8'

services:
  # ===========================================
  # Banco de Dados PostgreSQL
  # ===========================================
  postgres:
    image: postgres:15-alpine
    container_name: economia_postgres
    restart: always
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: economia_pro
      POSTGRES_INITDB_ARGS: "-E UTF8"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init_db.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    networks:
      - economia_network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ===========================================
  # Cache Redis
  # ===========================================
  redis:
    image: redis:7-alpine
    container_name: economia_redis
    restart: always
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    networks:
      - economia_network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ===========================================
  # Aplicação FastAPI
  # ===========================================
  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: economia_app
    restart: always
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/economia_pro
      REDIS_URL: redis://redis:6379/0
      ENVIRONMENT: production
      DEBUG: "False"
    volumes:
      - ./app:/app/app
      - ./templates:/app/templates
      - ./static:/app/static
      - ./uploads:/app/uploads
      - ./logs:/app/logs
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - economia_network
    command: >
      sh -c "
        alembic upgrade head &&
        python scripts/init_db.py &&
        uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
      "

  # ===========================================
  # Nginx (Proxy Reverso)
  # ===========================================
  nginx:
    image: nginx:alpine
    container_name: economia_nginx
    restart: always
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/sites:/etc/nginx/sites-enabled
      - ./static:/usr/share/nginx/html/static
      - ./uploads:/usr/share/nginx/html/uploads
      - ./certbot/conf:/etc/letsencrypt
      - ./certbot/www:/var/www/certbot
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - app
    networks:
      - economia_network
    command: "/bin/sh -c 'while :; do sleep 6h & wait $${!}; nginx -s reload; done & nginx -g \"daemon off;\"'"

  # ===========================================
  # Certbot (SSL/HTTPS)
  # ===========================================
  certbot:
    image: certbot/certbot
    container_name: economia_certbot
    restart: unless-stopped
    volumes:
      - ./certbot/conf:/etc/letsencrypt
      - ./certbot/www:/var/www/certbot
    networks:
      - economia_network
    entrypoint: "/bin/sh -c 'trap exit TERM; while :; do certbot renew; sleep 12h & wait $${!}; done;'"

  # ===========================================
  # Celery Worker (Tarefas Assíncronas)
  # ===========================================
  celery_worker:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: economia_celery_worker
    restart: always
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/economia_pro
      REDIS_URL: redis://redis:6379/0
    volumes:
      - ./app:/app/app
      - ./logs:/app/logs
    depends_on:
      - postgres
      - redis
    networks:
      - economia_network
    command: celery -A app.tasks worker --loglevel=info

  # ===========================================
  # Celery Beat (Agendador de Tarefas)
  # ===========================================
  celery_beat:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: economia_celery_beat
    restart: always
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/economia_pro
      REDIS_URL: redis://redis:6379/0
    volumes:
      - ./app:/app/app
      - ./logs:/app/logs
    depends_on:
      - postgres
      - redis
    networks:
      - economia_network
    command: celery -A app.tasks beat --loglevel=info

  # ===========================================
  # Flower (Monitoramento Celery)
  # ===========================================
  flower:
    image: mher/flower:latest
    container_name: economia_flower
    restart: always
    environment:
      CELERY_BROKER_URL: redis://redis:6379/0
      FLOWER_PORT: 5555
    ports:
      - "5555:5555"
    depends_on:
      - redis
    networks:
      - economia_network

  # ===========================================
  # PgAdmin (Interface PostgreSQL)
  # ===========================================
  pgadmin:
    image: dpage/pgadmin4:latest
    container_name: economia_pgadmin
    restart: always
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@economia.com
      PGADMIN_DEFAULT_PASSWORD: admin123
      PGADMIN_CONFIG_SERVER_MODE: 'False'
    volumes:
      - pgadmin_data:/var/lib/pgadmin
    ports:
      - "5050:80"
    depends_on:
      - postgres
    networks:
      - economia_network

# ===========================================
# Volumes
# ===========================================
volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
  pgadmin_data:
    driver: local

# ===========================================
# Networks
# ===========================================
networks:
  economia_network:
    driver: bridge