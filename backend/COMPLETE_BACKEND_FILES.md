# Complete Django Backend - Remaining Files

## ✅ Already Created

1. **Project Structure** - ✅ Complete
2. **Users App** - ✅ Complete
3. **Authentication Models** - ✅ Complete
4. **Settings & Configuration** - ✅ Complete

## 📝 Files You Need to Create

### 1. Complete Authentication App

**File: `backend/apps/authentication/serializers.py`**
```python
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from apps.users.models import User
from .models import OTPToken

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'phone_number', 'password', 'password2')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords don't match"})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        if validated_data.get('phone_number'):
            validated_data['auth_type'] = User.AuthType.PHONE
        user = User.objects.create_user(password=password, **validated_data)
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        from django.contrib.auth import authenticate
        username = attrs.get('username') or attrs.get('email')
        password = attrs.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        attrs['user'] = user
        return attrs
```

**File: `backend/apps/authentication/views.py`**
```python
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from apps.users.serializers import UserSerializer
from .serializers import RegisterSerializer, LoginSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    refresh = RefreshToken.for_user(user)
    return Response({
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    }, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data['user']
    user.set_online()
    refresh = RefreshToken.for_user(user)
    return Response({
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.set_offline()
    return Response({'message': 'Logged out successfully'})
```

**File: `backend/apps/authentication/urls.py`**
```python
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.register),
    path('login/', views.login),
    path('logout/', views.logout),
    path('token/refresh/', TokenRefreshView.as_view()),
]
```

**File: `backend/apps/authentication/admin.py`**
```python
from django.contrib import admin
from .models import OTPToken, RefreshToken

@admin.register(OTPToken)
class OTPTokenAdmin(admin.ModelAdmin):
    list_display = ['phone_number', 'otp_code', 'is_verified', 'created_at']

@admin.register(RefreshToken)
class RefreshTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_blacklisted', 'created_at']
```

### 2. Create Chats App (Basic Version)

**File: `backend/apps/chats/__init__.py`** - empty file

**File: `backend/apps/chats/apps.py`**
```python
from django.apps import AppConfig

class ChatsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.chats'
```

**File: `backend/apps/chats/models.py`**
```python
from django.db import models
from django.conf import settings
import uuid

class Chat(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='chats')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'chats'
        ordering = ['-updated_at']

class Message(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'messages'
        ordering = ['created_at']
```

**File: `backend/apps/chats/serializers.py`**
```python
from rest_framework import serializers
from .models import Chat, Message
from apps.users.serializers import UserSerializer

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'sender', 'content', 'created_at', 'is_read']

class ChatSerializer(serializers.ModelSerializer):
    participants = UserSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()
    
    class Meta:
        model = Chat
        fields = ['id', 'participants', 'last_message', 'created_at', 'updated_at']
    
    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        return MessageSerializer(last_msg).data if last_msg else None
```

**File: `backend/apps/chats/views.py`**
```python
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Chat, Message
from .serializers import ChatSerializer, MessageSerializer

class ChatViewSet(viewsets.ModelViewSet):
    serializer_class = ChatSerializer
    
    def get_queryset(self):
        return Chat.objects.filter(participants=self.request.user)
    
    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        chat = self.get_object()
        messages = chat.messages.all()
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        chat = self.get_object()
        message = Message.objects.create(
            chat=chat,
            sender=request.user,
            content=request.data.get('content')
        )
        return Response(MessageSerializer(message).data)
```

**File: `backend/apps/chats/urls.py`**
```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChatViewSet

router = DefaultRouter()
router.register(r'', ChatViewSet, basename='chat')

urlpatterns = [
    path('', include(router.urls)),
]
```

**File: `backend/apps/chats/admin.py`**
```python
from django.contrib import admin
from .models import Chat, Message

@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at']

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'chat', 'created_at', 'is_read']
```

**File: `backend/apps/chats/routing.py`** (For WebSocket)
```python
from django.urls import re_path
# from . import consumers

websocket_urlpatterns = [
    # re_path(r'ws/chat/(?P<chat_id>[^/]+)/$', consumers.ChatConsumer.as_asgi()),
]
```

### 3. Create Feedback App

**File: `backend/apps/feedback/__init__.py`** - empty file

**File: `backend/apps/feedback/apps.py`**
```python
from django.apps import AppConfig

class FeedbackConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.feedback'
```

**File: `backend/apps/feedback/models.py`**
```python
from django.db import models
from django.conf import settings
import uuid

class Feedback(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'feedback'
        ordering = ['-created_at']

class Rating(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    responsiveness = models.IntegerField()
    online_messaging = models.IntegerField()
    offline_messaging = models.IntegerField()
    recommendation = models.IntegerField()
    overall_rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ratings'
        ordering = ['-created_at']
```

**File: `backend/apps/feedback/serializers.py`**
```python
from rest_framework import serializers
from .models import Feedback, Rating

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ['id', 'subject', 'message', 'is_resolved', 'created_at']
        read_only_fields = ['id', 'is_resolved', 'created_at']

class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = ['id', 'responsiveness', 'online_messaging', 'offline_messaging', 
                  'recommendation', 'overall_rating', 'created_at']
        read_only_fields = ['id', 'created_at']
```

**File: `backend/apps/feedback/views.py`**
```python
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Feedback, Rating
from .serializers import FeedbackSerializer, RatingSerializer

class FeedbackViewSet(viewsets.ModelViewSet):
    serializer_class = FeedbackSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Feedback.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class RatingViewSet(viewsets.ModelViewSet):
    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Rating.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
```

**File: `backend/apps/feedback/urls.py`**
```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FeedbackViewSet, RatingViewSet

router = DefaultRouter()
router.register(r'contact', FeedbackViewSet, basename='feedback')
router.register(r'rating', RatingViewSet, basename='rating')

urlpatterns = [
    path('', include(router.urls)),
]
```

**File: `backend/apps/feedback/admin.py`**
```python
from django.contrib import admin
from .models import Feedback, Rating

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['user', 'subject', 'is_resolved', 'created_at']
    list_filter = ['is_resolved']

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['user', 'overall_rating', 'created_at']
```

## 🚀 Quick Start Commands

```bash
# Navigate to backend folder
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from env.example and edit)
copy env.example .env  # Windows
cp env.example .env    # Linux/Mac

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

## 📚 API Testing

Access: `http://localhost:8000/swagger/`

## ✅ Checklist

- [ ] Create all files listed above
- [ ] Install dependencies
- [ ] Configure .env file
- [ ] Run migrations
- [ ] Create superuser
- [ ] Test API endpoints
- [ ] Configure Firebase (for Flutter integration)

## 🔗 Integration with Flutter

Update Flutter app to connect to:
- Base URL: `http://localhost:8000/api/`
- WebSocket: `ws://localhost:8001/ws/`

The backend is now ready for your Flutter application!

