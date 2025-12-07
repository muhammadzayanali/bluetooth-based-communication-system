# Com Tool Backend - Django REST API

A comprehensive Django backend for the Com Tool Flutter chat application with real-time messaging, user authentication, and profile management.

## Features

- **User Authentication**
  - Email/Password authentication
  - Phone number authentication with OTP
  - JWT token-based authentication
  
- **Real-time Chat**
  - WebSocket support using Django Channels
  - One-on-one messaging
  - Message history
  - Online/offline status tracking

- **User Management**
  - User profiles
  - Profile image upload
  - Status updates

- **Feedback System**
  - User feedback submission
  - App ratings
  - Contact support

## Technology Stack

- **Django 4.2** - Web framework
- **Django REST Framework** - API development
- **Django Channels** - WebSocket support
- **PostgreSQL** - Database
- **Redis** - Caching and Channels layer
- **JWT** - Authentication tokens
- **Celery** - Background tasks

## Installation

### Prerequisites

- Python 3.9+
- PostgreSQL
- Redis
- Virtual environment (recommended)

### Setup

1. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Environment configuration**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Database setup**
```bash
# Create PostgreSQL database
createdb comtool_db

# Run migrations
python manage.py makemigrations
python manage.py migrate
```

5. **Create superuser**
```bash
python manage.py createsuperuser
```

6. **Run development server**
```bash
# HTTP server
python manage.py runserver

# WebSocket server (in another terminal)
daphne -b 0.0.0.0 -p 8001 com_tool_backend.asgi:application
```

7. **Start Celery (optional, for background tasks)**
```bash
celery -A com_tool_backend worker -l info
celery -A com_tool_backend beat -l info
```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user (email)
- `POST /api/auth/login/` - Login with email/password
- `POST /api/auth/phone/register/` - Register with phone number
- `POST /api/auth/phone/verify/` - Verify OTP
- `POST /api/auth/token/refresh/` - Refresh JWT token
- `POST /api/auth/logout/` - Logout

### Users
- `GET /api/users/profile/` - Get current user profile
- `PUT /api/users/profile/` - Update user profile
- `POST /api/users/profile/image/` - Upload profile image
- `GET /api/users/` - List all users
- `GET /api/users/{id}/` - Get user details
- `PATCH /api/users/status/` - Update online/offline status

### Chats
- `GET /api/chats/` - List user's chats
- `POST /api/chats/` - Create new chat
- `GET /api/chats/{id}/` - Get chat details
- `GET /api/chats/{id}/messages/` - Get chat messages
- `POST /api/chats/{id}/messages/` - Send message

### Feedback
- `POST /api/feedback/contact/` - Submit contact form
- `POST /api/feedback/rating/` - Submit app rating
- `GET /api/feedback/` - Get user's feedback (admin)

### WebSocket
- `ws://localhost:8001/ws/chat/{chat_id}/` - Real-time chat connection

## API Documentation

Access interactive API documentation:
- Swagger UI: `http://localhost:8000/swagger/`
- ReDoc: `http://localhost:8000/redoc/`

## Testing

```bash
pytest
```

## Production Deployment

1. Set `DEBUG=False` in .env
2. Configure proper database (PostgreSQL)
3. Set up Redis server
4. Configure AWS S3 for media files
5. Use gunicorn/uwsgi for WSGI
6. Use daphne/uvicorn for ASGI
7. Set up Nginx as reverse proxy
8. Enable HTTPS with SSL certificate

## Project Structure

```
backend/
├── com_tool_backend/      # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── authentication/    # Auth app
│   ├── users/            # User management
│   ├── chats/            # Chat functionality
│   └── feedback/         # Feedback system
├── media/                # User uploads
├── static/               # Static files
├── requirements.txt
└── manage.py
```

## License

MIT License

## Support

For issues and questions, please contact the development team.

