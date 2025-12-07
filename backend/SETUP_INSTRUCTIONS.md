# Complete Django Backend Setup Instructions

## What Has Been Created

### ✅ Project Structure
- Django project: `com_tool_backend`
- Apps created:
  - `apps.users` - User management
  - `apps.authentication` - Auth system
  - `apps.chats` - Chat functionality  
  - `apps.feedback` - Feedback system

### ✅ Files Created
1. **Project Configuration**
   - `requirements.txt` - All dependencies
   - `manage.py` - Django management script
   - `env.example` - Environment variables template
   - `.gitignore` - Git ignore rules
   - `README.md` - Project documentation

2. **Core Settings**
   - `com_tool_backend/settings.py` - Django settings
   - `com_tool_backend/urls.py` - URL routing
   - `com_tool_backend/asgi.py` - ASGI configuration (WebSockets)
   - `com_tool_backend/wsgi.py` - WSGI configuration
   - `com_tool_backend/celery.py` - Background tasks
   - `com_tool_backend/exceptions.py` - Error handling

3. **Users App** (COMPLETE)
   - models.py - User, UserDevice, BlockedUser
   - serializers.py - All user serializers
   - views.py - User CRUD + profile management
   - urls.py - User API endpoints
   - permissions.py - Custom permissions
   - signals.py - User signals
   - admin.py - Admin configuration
   - tasks.py - Background tasks

4. **Authentication App** (PARTIAL - needs completion)
   - models.py - OTPToken, RefreshToken
   - Need: serializers.py, views.py, urls.py, admin.py

## Next Steps to Complete

### 1. Complete Authentication App

Create `backend/apps/authentication/serializers.py`:
- RegisterSerializer (email/phone)
- LoginSerializer
- OTPVerifySerializer
- TokenRefreshSerializer

Create `backend/apps/authentication/views.py`:
- RegisterView
- LoginView
- OTPRequestView, OTPVerifyView
- LogoutView
- TokenRefreshView

Create `backend/apps/authentication/urls.py`

### 2. Create Chats App

Files needed:
- `models.py` - Chat, Message, ChatParticipant
- `serializers.py` - Chat and Message serializers
- `views.py` - Chat CRUD, messaging
- `consumers.py` - WebSocket consumers
- `routing.py` - WebSocket URL routing
- `urls.py` - HTTP API endpoints
- `admin.py`

### 3. Create Feedback App

Files needed:
- `models.py` - Feedback, Rating
- `serializers.py`
- `views.py`
- `urls.py`
- `admin.py`

### 4. Database Setup

```bash
# Create PostgreSQL database
createdb comtool_db

# Or use SQLite for development (no setup needed)
```

### 5. Install and Run

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp env.example .env
# Edit .env with your settings

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver

# In another terminal, run WebSocket server
daphne -b 0.0.0.0 -p 8001 com_tool_backend.asgi:application
```

## API Endpoints (When Complete)

### Authentication
- POST `/api/auth/register/` - Register with email
- POST `/api/auth/login/` - Login
- POST `/api/auth/phone/register/` - Register with phone
- POST `/api/auth/phone/verify/` - Verify OTP
- POST `/api/auth/token/refresh/` - Refresh token
- POST `/api/auth/logout/` - Logout

### Users
- GET `/api/users/` - List users
- GET `/api/users/me/` - Current user profile
- PUT `/api/users/update_profile/` - Update profile
- POST `/api/users/upload_profile_image/` - Upload image
- POST `/api/users/change_password/` - Change password
- PATCH `/api/users/update_status/` - Update status
- GET `/api/users/search/?query=` - Search users
- GET `/api/users/online_users/` - Online users

### Chats
- GET `/api/chats/` - List chats
- POST `/api/chats/` - Create chat
- GET `/api/chats/{id}/` - Chat details
- GET `/api/chats/{id}/messages/` - Get messages
- POST `/api/chats/{id}/messages/` - Send message
- WS `/ws/chat/{id}/` - WebSocket connection

### Feedback
- POST `/api/feedback/contact/` - Submit feedback
- POST `/api/feedback/rating/` - Submit rating
- GET `/api/feedback/` - List feedback (admin)

## Features Implemented

✅ Custom User model with email/phone auth
✅ JWT authentication
✅ Profile image upload with ImageKit
✅ User status tracking (online/offline)
✅ User search
✅ Device management
✅ Block user functionality
✅ API documentation (Swagger/ReDoc)
✅ CORS configuration
✅ Error handling
✅ Logging
✅ Background tasks (Celery)
✅ WebSocket support (Channels)
✅ Admin interface

## Security Features

- Password validation
- JWT token rotation
- Token blacklisting
- CORS configuration
- Rate limiting (can be added)
- SQL injection protection (Django ORM)
- XSS protection
- CSRF protection

## Production Checklist

- [ ] Set DEBUG=False
- [ ] Configure PostgreSQL
- [ ] Set up Redis
- [ ] Configure AWS S3 for media
- [ ] Set up email service
- [ ] Enable HTTPS
- [ ] Set secure cookies
- [ ] Configure Celery workers
- [ ] Set up monitoring
- [ ] Configure backup strategy

## Testing

```bash
pytest
```

## Support

For issues, check:
1. Django logs: `logs/django.log`
2. Console output
3. Admin interface: `http://localhost:8000/admin/`
4. API docs: `http://localhost:8000/swagger/`

