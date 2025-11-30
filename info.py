"""
Environment Variables Configuration Template
============================================

Copy this file to .env and populate with actual values.

CRITICAL SECURITY VARIABLES:
"""

# Django Core Settings
DJANGO_SECRET_KEY = "your-secret-key-here-use-django-secret-key-generator"
DJANGO_DEBUG = "False"  # Set to True only in development
DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,yourdomain.com"

# Database Configuration
# For SQLite (default):
# DATABASE_ENGINE = "django.db.backends.sqlite3"
# DATABASE_NAME = "db.sqlite3"

# For PostgreSQL (recommended for production):
# DATABASE_ENGINE = "django.db.backends.postgresql"
# DATABASE_NAME = "tictactoe_db"
# DATABASE_USER = "postgres"
# DATABASE_PASSWORD = "your-db-password"
# DATABASE_HOST = "localhost"
# DATABASE_PORT = "5432"

# Redis Configuration
REDIS_HOST = "localhost"
REDIS_PORT = "6379"
REDIS_DB = "0"
REDIS_PASSWORD = ""  # Leave empty if no password

# Celery Configuration
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

# CORS Settings
CORS_ALLOWED_ORIGINS = "http://localhost:3000,http://localhost:8000"

# CSRF Settings
CSRF_TRUSTED_ORIGINS = "http://localhost:3000,http://localhost:8000"

# Timezone
TZ = "UTC"  # Or your timezone, e.g., "Asia/Kolkata"

# Session Settings
SESSION_COOKIE_AGE = "1209600"  # 2 weeks in seconds
SESSION_COOKIE_SECURE = "True"  # Set to True in production with HTTPS
SESSION_COOKIE_HTTPONLY = "True"
SESSION_COOKIE_SAMESITE = "Lax"

# CSRF Token
CSRF_COOKIE_SECURE = "True"  # Set to True in production with HTTPS
CSRF_COOKIE_HTTPONLY = "False"  # Must be False for JavaScript access
CSRF_COOKIE_SAMESITE = "Lax"

# Security Settings (Production)
SECURE_SSL_REDIRECT = "False"  # Set to True in production with HTTPS
SECURE_HSTS_SECONDS = "31536000"  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = "True"
SECURE_HSTS_PRELOAD = "True"
SECURE_CONTENT_TYPE_NOSNIFF = "True"
SECURE_BROWSER_XSS_FILTER = "True"
X_FRAME_OPTIONS = "DENY"

# Rate Limiting (if implemented)
RATE_LIMIT_ENABLE = "True"
RATE_LIMIT_PER_MINUTE = "60"

# WebSocket Configuration
WEBSOCKET_ACCEPT_ALL = "False"  # Set to True only in development

# Logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
