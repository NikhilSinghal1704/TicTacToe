# TicTacToe Setup Guide

## Prerequisites

- Python 3.8+
- Redis Server
- pip (Python package manager)
- virtualenv (recommended)

## Installation Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd TicTacToe
```

### 2. Create Virtual Environment
```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Copy `info.py` to `.env` and configure:

```bash
cp info.py .env
```

Edit `.env` and set required values:

**Required Variables:**
```env
DJANGO_SECRET_KEY="your-secret-key-here"
DJANGO_DEBUG="False"
DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"

REDIS_HOST="localhost"
REDIS_PORT="6379"

CORS_ALLOWED_ORIGINS="http://localhost:3000"
CSRF_TRUSTED_ORIGINS="http://localhost:3000"
```

**Generate Secret Key:**
```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

### 5. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### 8. Install and Start Redis

**Ubuntu/Debian:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

**macOS:**
```bash
brew install redis
brew services start redis
```

**Windows:**
Download from https://redis.io/download or use WSL

Verify Redis is running:
```bash
redis-cli ping
# Should return: PONG
```

## Running the Application

### Development Mode

**Terminal 1 - Django Server:**
```bash
source env/bin/activate
python manage.py runserver
```

**Terminal 2 - Celery Worker (Optional):**
```bash
source env/bin/activate
celery -A game worker -l info
```

**Terminal 3 - Celery Beat (Optional):**
```bash
source env/bin/activate
celery -A game beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

### Production Mode

Use a production ASGI server like Daphne or Uvicorn:

**With Daphne:**
```bash
pip install daphne
daphne -b 0.0.0.0 -p 8000 game.asgi:application
```

**With Uvicorn:**
```bash
pip install uvicorn
uvicorn game.asgi:application --host 0.0.0.0 --port 8000
```

**With Gunicorn + Uvicorn:**
```bash
gunicorn game.asgi:application -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Testing the API

### Using cURL

**Register:**
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "password2": "testpass123"
  }'
```

**Login:**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

**Create Room:**
```bash
curl -X POST http://localhost:8000/api/rooms/create/ \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

### Using Python Requests

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Register
response = requests.post(f"{BASE_URL}/auth/register/", json={
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "password2": "testpass123"
})
token = response.json()["token"]

# Create room
headers = {"Authorization": f"Token {token}"}
response = requests.post(f"{BASE_URL}/rooms/create/", headers=headers)
room = response.json()
print(f"Room code: {room['code']}")
```

## WebSocket Testing

### Using JavaScript

```javascript
const token = "YOUR_TOKEN_HERE";
const roomCode = "123456";

// Connect to WebSocket
const ws = new WebSocket(`ws://localhost:8000/ws/tictactoe/${roomCode}/`);

ws.onopen = () => {
    console.log("Connected to room");
    
    // Get current state
    ws.send(JSON.stringify({
        type: "get_state"
    }));
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log("Received:", data);
};

ws.onerror = (error) => {
    console.error("WebSocket error:", error);
};

ws.onclose = () => {
    console.log("Disconnected from room");
};
```

## Common Issues & Solutions

### Issue: Redis Connection Error
```
Error: Error 111 connecting to localhost:6379. Connection refused.
```
**Solution:** Make sure Redis is running:
```bash
redis-cli ping
sudo systemctl start redis  # Linux
brew services start redis   # macOS
```

### Issue: Authentication Error on WebSocket
```
WebSocket closed with code 4001
```
**Solution:** WebSocket authentication is handled by Django's auth middleware. Make sure you're authenticated via session or implement custom token authentication in the consumer.

### Issue: CORS Error
```
Access to XMLHttpRequest has been blocked by CORS policy
```
**Solution:** Add your frontend URL to `CORS_ALLOWED_ORIGINS` in `.env`:
```env
CORS_ALLOWED_ORIGINS="http://localhost:3000,http://localhost:8080"
```

### Issue: Static Files Not Loading
```
404 on /static/...
```
**Solution:**
```bash
python manage.py collectstatic --noinput
```

## Project Structure

```
TicTacToe/
├── game/                   # Django project settings
│   ├── settings.py        # Main settings (now using env vars)
│   ├── urls.py           # Main URL configuration
│   ├── asgi.py           # ASGI configuration
│   └── celery.py         # Celery configuration
│
├── tictactoe/            # Main application
│   ├── models.py         # Database models (Room, Game)
│   ├── views.py          # REST API views
│   ├── serializers.py    # DRF serializers
│   ├── consumers.py      # WebSocket consumer
│   ├── permissions.py    # Custom permissions
│   ├── urls.py           # App URL patterns
│   ├── tasks.py          # Celery tasks
│   ├── admin.py          # Django admin config
│   └── websocket_utils.py # WebSocket broadcasting utilities
│
├── info.py               # Environment variables template
├── requirements.txt      # Python dependencies
├── manage.py            # Django management script
├── db.sqlite3           # SQLite database (dev)
├── API_DOCUMENTATION.md # API documentation
├── SECURITY.md          # Security audit report
└── SETUP.md            # This file
```

## Admin Panel

Access the Django admin at: http://localhost:8000/admin/

Login with the superuser credentials you created.

You can:
- View all rooms and games
- Manually manage users
- Monitor game activity
- Configure periodic tasks (Celery Beat)

## Scheduled Tasks

Configure periodic tasks in Django Admin under "Periodic Tasks":

1. **Cleanup Inactive Rooms** (Recommended: Every hour)
   - Task: `tictactoe.tasks.cleanup_inactive_rooms`
   - Schedule: Crontab - `0 * * * *`

2. **Cleanup Old Games** (Recommended: Daily)
   - Task: `tictactoe.tasks.cleanup_old_finished_games`
   - Schedule: Crontab - `0 0 * * *`

## Production Deployment

See `SECURITY.md` for production deployment checklist.

Key points:
- Set `DEBUG=False`
- Use PostgreSQL instead of SQLite
- Set up HTTPS with proper certificates
- Configure firewall rules
- Use environment-specific `.env` files
- Enable all security headers
- Set up monitoring and logging
- Use a process manager (systemd, supervisor)
- Set up reverse proxy (nginx, Apache)

## Support

For issues and questions, please check:
- `API_DOCUMENTATION.md` - Complete API reference
- `SECURITY.md` - Security information
- Django documentation: https://docs.djangoproject.com/
- DRF documentation: https://www.django-rest-framework.org/
- Channels documentation: https://channels.readthedocs.io/

## License

[Your License Here]
