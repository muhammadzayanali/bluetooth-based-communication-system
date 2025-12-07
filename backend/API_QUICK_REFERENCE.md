# 🔥 Django API Quick Reference

## 🚀 Server Info
- **Base URL**: `http://localhost:8000/api/`
- **Admin**: `http://localhost:8000/admin/` (admin / admin123)
- **Docs**: `http://localhost:8000/api/docs/`

---

## 📌 Authentication Endpoints

### Register
```http
POST /api/auth/register/
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "Password123!",
  "password2": "Password123!"
}

Response: {
  "success": true,
  "user": {...},
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhb...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhb..."
  }
}
```

### Login
```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "Password123!"
}

Response: {
  "success": true,
  "user": {...},
  "tokens": {
    "access": "...",
    "refresh": "..."
  }
}
```

### Logout
```http
POST /api/auth/logout/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "message": "Logged out successfully"
}
```

### Request OTP (Phone Auth)
```http
POST /api/auth/phone/request-otp/
Content-Type: application/json

{
  "phone_number": "+1234567890"
}

Response: {
  "success": true,
  "message": "OTP sent successfully",
  "otp_code": "123456",  // REMOVE IN PRODUCTION
  "expires_in": "10 minutes"
}
```

### Verify OTP
```http
POST /api/auth/phone/verify-otp/
Content-Type: application/json

{
  "phone_number": "+1234567890",
  "otp_code": "123456"
}

Response: {
  "success": true,
  "message": "OTP verified successfully",
  "phone_verified": true
}
```

### Refresh Token
```http
POST /api/auth/token/refresh/
Content-Type: application/json

{
  "refresh": "YOUR_REFRESH_TOKEN"
}

Response: {
  "access": "NEW_ACCESS_TOKEN",
  "refresh": "NEW_REFRESH_TOKEN"
}
```

---

## 👤 User Endpoints

### Get My Profile
```http
GET /api/users/me/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "id": "uuid",
  "username": "john_doe",
  "email": "john@example.com",
  "phone_number": "+1234567890",
  "is_online": true,
  "status": "Hey there!",
  "image_url": "http://...",
  "created_at": "2025-12-08T..."
}
```

### Update Profile
```http
PATCH /api/users/me/
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "username": "new_username",
  "status": "New status message",
  "image_url": "http://example.com/image.jpg"
}

Response: {
  "success": true,
  "user": {...}
}
```

### Get Online Users
```http
GET /api/users/online/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: [
  {
    "id": "uuid",
    "username": "user1",
    "is_online": true,
    ...
  },
  ...
]
```

### Search Users
```http
GET /api/users/search/?q=john
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: [
  {
    "id": "uuid",
    "username": "john_doe",
    "email": "john@example.com",
    ...
  },
  ...
]
```

### Block User
```http
POST /api/users/{user_id}/block/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "message": "User blocked successfully"
}
```

### Unblock User
```http
POST /api/users/{user_id}/unblock/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "message": "User unblocked successfully"
}
```

---

## 💬 Chat Endpoints

### Get All My Chats
```http
GET /api/chats/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "data": [
    {
      "id": "chat-uuid",
      "participants": [...],
      "last_message": {...},
      "unread_count": 5,
      "created_at": "...",
      "updated_at": "..."
    },
    ...
  ]
}
```

### Create New Chat
```http
POST /api/chats/
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "participant_ids": ["user-uuid-1", "user-uuid-2"]
}

Response: {
  "id": "chat-uuid",
  "participants": [...],
  ...
}
```

### Get Chat Details
```http
GET /api/chats/{chat_id}/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "id": "chat-uuid",
  "participants": [...],
  "last_message": {...},
  ...
}
```

### Get Chat Messages
```http
GET /api/chats/{chat_id}/messages/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "data": [
    {
      "id": "msg-uuid",
      "sender": {...},
      "content": "Hello!",
      "is_read": false,
      "created_at": "..."
    },
    ...
  ]
}
```

### Send Message
```http
POST /api/chats/{chat_id}/send_message/
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "content": "Hello, how are you?"
}

Response: {
  "id": "msg-uuid",
  "sender": {...},
  "content": "Hello, how are you?",
  "is_read": false,
  "created_at": "..."
}
```

### Mark Messages as Read
```http
POST /api/chats/{chat_id}/mark_read/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "messages_marked": 5
}
```

### Find or Create Chat
```http
POST /api/chats/find_or_create/
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "user_id": "other-user-uuid"
}

Response: {
  "success": true,
  "data": {...},
  "created": false  // true if new chat was created
}
```

---

## 📝 Feedback Endpoints

### Submit Contact Form
```http
POST /api/feedback/contact/
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Doe",
  "subject": "Bug Report",
  "message": "I found a bug in the app...",
  "email": "john@example.com"  // Optional
}

Response: {
  "success": true,
  "message": "Contact form submitted successfully",
  "data": {...}
}
```

### Get My Contact Forms
```http
GET /api/feedback/contact/my/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "data": [...]
}
```

### Submit App Rating
```http
POST /api/feedback/rating/
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "responsive_rating": 4.5,
  "online_messages_rating": 5.0,
  "offline_messages_rating": 4.0,
  "recommendation_rating": 4.5,
  "overall_rating": 4.5,
  "review_text": "Great app!"  // Optional
}

Response: {
  "success": true,
  "message": "Rating submitted successfully",
  "data": {...}
}
```

### Get My Rating
```http
GET /api/feedback/rating/my/
Authorization: Bearer YOUR_ACCESS_TOKEN

Response: {
  "success": true,
  "data": {
    "responsive_rating": 4.5,
    "online_messages_rating": 5.0,
    "offline_messages_rating": 4.0,
    "recommendation_rating": 4.5,
    "overall_rating": 4.5,
    "average_rating": 4.5,
    "review_text": "Great app!",
    ...
  }
}
```

### Get Average Ratings
```http
GET /api/feedback/rating/averages/
(No authentication required)

Response: {
  "success": true,
  "data": {
    "averages": {
      "responsive": 4.3,
      "online_messages": 4.5,
      "offline_messages": 4.1,
      "recommendation": 4.4,
      "overall": 4.3
    },
    "total_ratings": 150
  }
}
```

---

## 🔑 Authentication Headers

All protected endpoints require an `Authorization` header:

```http
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

---

## ⚡ Quick Test (cURL)

```bash
# 1. Register
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"Test123!","password2":"Test123!"}'

# 2. Login & Save Token
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"Test123!"}' \
  | jq -r '.tokens.access')

# 3. Get Profile
curl -X GET http://localhost:8000/api/users/me/ \
  -H "Authorization: Bearer $TOKEN"

# 4. Search Users
curl -X GET "http://localhost:8000/api/users/search/?q=test" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📱 Flutter Integration Example

```dart
// Initialize services
final tokenStorage = TokenStorage();
final apiClient = ApiClient(tokenStorage);
final authService = AuthApiService(apiClient, tokenStorage);

// Login
final response = await authService.loginUser(
  email: 'test@test.com',
  password: 'Test123!',
);

if (response != null) {
  // Tokens are automatically saved
  print('Login successful!');
  
  // Now make authenticated requests
  final userService = UserApiService(apiClient);
  final profile = await userService.getMyProfile();
  print('Username: ${profile['username']}');
}
```

---

## 🎯 Common Response Codes

- `200 OK` - Success
- `201 Created` - Resource created
- `400 Bad Request` - Invalid data
- `401 Unauthorized` - Invalid/missing token
- `403 Forbidden` - Permission denied
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

**Happy Coding! 🚀**

