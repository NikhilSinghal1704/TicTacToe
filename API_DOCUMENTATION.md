# TicTacToe API Documentation

## Overview
A real-time multiplayer TicTacToe game built with Django, Django REST Framework, and Django Channels.

## Security Improvements Implemented

### 1. Authentication & Authorization
- ✅ **Token-based authentication** using Django REST Framework's TokenAuthentication
- ✅ **User registration and login** with proper password validation
- ✅ **Permission classes** to restrict access to authenticated users only
- ✅ **Custom permissions** for room hosts and game players

### 2. Vulnerabilities Fixed

#### Critical Issues:
1. **No Authentication** - Previously anyone could create/delete rooms and make moves
   - **Fixed**: All endpoints now require authentication via token
   
2. **Hardcoded Credentials** - Redis host and other settings were hardcoded
   - **Fixed**: All sensitive data moved to environment variables
   
3. **CORS Wide Open** - `CORS_ALLOW_ALL_ORIGINS = True`
   - **Fixed**: Specific origins configured via environment variables
   
4. **Debug Mode in Production** - Could expose sensitive information
   - **Fixed**: DEBUG mode controlled via environment variable
   
5. **Weak Secret Key** - No proper secret key management
   - **Fixed**: Secret key loaded from environment variables

6. **No Input Validation** - Player IDs and moves not validated
   - **Fixed**: Comprehensive serializer validation
   
7. **Business Logic in WebSocket Consumer** - Difficult to test and secure
   - **Fixed**: All business logic moved to REST API views
   
8. **No Rate Limiting** - Vulnerable to DDoS attacks
   - **Prepared**: Settings structure ready for rate limiting implementation

9. **Insecure Session Cookies** - Not using secure/httponly flags
   - **Fixed**: Proper cookie security flags in production

10. **Missing Security Headers** - No HSTS, XSS protection, etc.
    - **Fixed**: Security headers configured for production

### 3. Architecture Improvements

#### Separation of Concerns:
- **REST API** handles all business logic and database operations
- **WebSocket Consumer** only handles real-time broadcasting
- **Serializers** handle validation and data transformation
- **Permissions** handle authorization logic

#### Code Quality:
- Comprehensive docstrings on all classes and methods
- Type hints where applicable
- Proper error handling and logging
- Industry-standard Django project structure

## API Endpoints

### Authentication

#### Register User
```http
POST /api/auth/register/
Content-Type: application/json

{
    "username": "user123",
    "email": "user@example.com",
    "password": "securepass123",
    "password2": "securepass123"
}

Response: 201 Created
{
    "user": {
        "id": 1,
        "username": "user123",
        "email": "user@example.com",
        "date_joined": "2025-11-28 10:00:00"
    },
    "token": "abc123token456def",
    "message": "User registered successfully"
}
```

#### Login
```http
POST /api/auth/login/
Content-Type: application/json

{
    "username": "user123",
    "password": "securepass123"
}

Response: 200 OK
{
    "user": {...},
    "token": "abc123token456def",
    "message": "Login successful"
}
```

#### Logout
```http
POST /api/auth/logout/
Authorization: Token abc123token456def

Response: 200 OK
{
    "message": "Logout successful"
}
```

#### Get Profile
```http
GET /api/auth/profile/
Authorization: Token abc123token456def

Response: 200 OK
{
    "id": 1,
    "username": "user123",
    "email": "user@example.com",
    "date_joined": "2025-11-28 10:00:00"
}
```

### Room Management

#### Create Room
```http
POST /api/rooms/create/
Authorization: Token abc123token456def

Response: 201 Created
{
    "id": 1,
    "code": "123456",
    "created_at": "2025-11-28 10:00:00",
    "host_id": "1",
    "players": ["1"],
    "player_count": 1,
    "has_space": true,
    "last_activity": "2025-11-28 10:00:00"
}
```

#### List Active Rooms
```http
GET /api/rooms/
Authorization: Token abc123token456def

Response: 200 OK
{
    "count": 10,
    "next": null,
    "previous": null,
    "results": [...]
}
```

#### Get Room Details
```http
GET /api/rooms/123456/
Authorization: Token abc123token456def

Response: 200 OK
{...room details...}
```

#### Join Room
```http
POST /api/rooms/123456/join/
Authorization: Token abc123token456def

Response: 200 OK
{
    "message": "Joined room successfully",
    "room": {...}
}
```

#### Leave Room
```http
POST /api/rooms/123456/leave/
Authorization: Token abc123token456def

Response: 200 OK
{
    "message": "Left room successfully"
}
```

#### Delete Room
```http
DELETE /api/rooms/123456/delete/
Authorization: Token abc123token456def

Response: 200 OK
{
    "message": "Room 123456 deleted successfully"
}
```

### Game Management

#### Start Game
```http
POST /api/rooms/123456/start-game/
Authorization: Token abc123token456def

Response: 201 Created
{
    "message": "Game started",
    "game": {
        "id": 1,
        "room": 1,
        "room_code": "123456",
        "x_player": "1",
        "o_player": "2",
        "board": ["", "", "", "", "", "", "", "", ""],
        "finished": false,
        "winner": null,
        "current_turn": "X",
        "move_count": 0
    }
}
```

#### Make Move
```http
POST /api/games/1/move/
Authorization: Token abc123token456def
Content-Type: application/json

{
    "index": 4
}

Response: 200 OK
{
    "message": "Move made successfully",
    "game": {...}
}
```

#### Get Active Game
```http
GET /api/rooms/123456/active-game/
Authorization: Token abc123token456def

Response: 200 OK
{...game details...}
```

#### Get Game History
```http
GET /api/rooms/123456/history/
Authorization: Token abc123token456def

Response: 200 OK
[
    {
        "id": 1,
        "x_player": "1",
        "o_player": "2",
        "board": ["X", "O", "X", "O", "X", "O", "X", "", ""],
        "finished": true,
        "winner": "X"
    },
    ...
]
```

## WebSocket Connection

### Connect to Room
```javascript
const token = "abc123token456def";
const roomCode = "123456";
const ws = new WebSocket(`ws://localhost:8000/ws/tictactoe/${roomCode}/`);

// Note: You need to handle authentication in the WebSocket connection
// This is done via Django's AuthMiddleware in the consumer
```

### WebSocket Message Types

#### Client → Server

**Ping (Keepalive)**
```json
{
    "type": "ping",
    "timestamp": 1234567890
}
```

**Get Current State**
```json
{
    "type": "get_state"
}
```

#### Server → Client

**Connected**
```json
{
    "type": "connected",
    "message": "Connected to room",
    "room_code": "123456",
    "user_id": "1"
}
```

**User Joined**
```json
{
    "type": "user_joined",
    "user_id": "2",
    "players": ["1", "2"]
}
```

**User Left**
```json
{
    "type": "user_left",
    "user_id": "2"
}
```

**Game Started**
```json
{
    "type": "game_started",
    "game_id": 1,
    "x_player": "1",
    "o_player": "2",
    "board": ["", "", "", "", "", "", "", "", ""]
}
```

**Game Updated**
```json
{
    "type": "game_updated",
    "game_id": 1,
    "board": ["X", "", "", "", "", "", "", "", ""],
    "finished": false,
    "winner": null,
    "current_turn": "O"
}
```

**Room Updated**
```json
{
    "type": "room_updated",
    "players": ["1", "2"],
    "host_id": "1"
}
```

**Current State**
```json
{
    "type": "current_state",
    "room": {
        "code": "123456",
        "players": ["1", "2"],
        "host_id": "1"
    },
    "game": {
        "id": 1,
        "x_player": "1",
        "o_player": "2",
        "board": ["X", "O", "", "", "", "", "", "", ""],
        "finished": false,
        "winner": null,
        "current_turn": "X"
    }
}
```

## Environment Setup

1. Copy `info.py` to `.env` and populate with actual values
2. Generate a secure Django secret key:
   ```bash
   python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
   ```
3. Configure Redis (required for Channels and Celery)
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```
6. Start the development server:
   ```bash
   python manage.py runserver
   ```
7. Start Celery worker (optional):
   ```bash
   celery -A game worker -l info
   ```
8. Start Celery beat (optional):
   ```bash
   celery -A game beat -l info
   ```

## Celery Tasks

### Cleanup Inactive Rooms
Automatically removes rooms inactive for more than 1 hour.

### Cleanup Old Finished Games
Removes finished games older than 7 days.

## Production Deployment Checklist

- [ ] Set `DEBUG=False` in environment
- [ ] Generate and set a strong `DJANGO_SECRET_KEY`
- [ ] Configure proper `ALLOWED_HOSTS`
- [ ] Set up HTTPS and enable `SECURE_SSL_REDIRECT`
- [ ] Configure proper CORS origins
- [ ] Use PostgreSQL instead of SQLite
- [ ] Set up proper logging
- [ ] Enable security headers (HSTS, etc.)
- [ ] Set secure cookie flags
- [ ] Configure Redis with password
- [ ] Set up proper static file serving
- [ ] Configure firewall rules
- [ ] Set up monitoring and alerting
- [ ] Implement rate limiting
- [ ] Regular security audits

## License

[Your License Here]
