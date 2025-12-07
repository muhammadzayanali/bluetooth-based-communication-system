#!/usr/bin/env python
"""
Quick setup script to complete the remaining Django app files
Run this after creating the basic structure
"""

import os
import sys

# Remaining files content templates

AUTHENTICATION_SERIALIZERS = '''"""
Authentication serializers
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from apps.users.models import User
from apps.users.serializers import UserSerializer
from .models import OTPToken


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'phone_number', 'password', 'password2', 'first_name', 'last_name')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords don't match."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        
        if validated_data.get('phone_number'):
            validated_data['auth_type'] = User.AuthType.PHONE
        else:
            validated_data['auth_type'] = User.AuthType.EMAIL
        
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    phone_number = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        username = attrs.get('username')
        email = attrs.get('email')
        phone_number = attrs.get('phone_number')
        password = attrs.get('password')
        
        if not (username or email or phone_number):
            raise serializers.ValidationError("Must provide username, email, or phone number")
        
        user = None
        if username:
            user = User.objects.filter(username=username).first()
        elif email:
            user = User.objects.filter(email=email).first()
        elif phone_number:
            user = User.objects.filter(phone_number=phone_number).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                raise serializers.ValidationError("User account is disabled.")
            attrs['user'] = user
            return attrs
        
        raise serializers.ValidationError("Invalid credentials.")


class OTPRequestSerializer(serializers.Serializer):
    phone_number = serializers.CharField(required=True)


class OTPVerifySerializer(serializers.Serializer):
    phone_number = serializers.CharField(required=True)
    otp_code = serializers.CharField(required=True, max_length=6)
'''

AUTH_VIEWS = '''"""
Authentication views
"""

from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from apps.users.serializers import UserSerializer
from .serializers import RegisterSerializer, LoginSerializer, OTPRequestSerializer, OTPVerifySerializer
from .models import OTPToken


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'success': True,
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = serializer.validated_data['user']
    user.set_online()
    
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'success': True,
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout(request):
    request.user.set_offline()
    return Response({'success': True, 'message': 'Logged out successfully'})


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_otp(request):
    serializer = OTPRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    phone_number = serializer.validated_data['phone_number']
    otp = OTPToken.generate_otp(phone_number)
    
    # TODO: Send OTP via SMS service (Twilio, etc.)
    # For development, return OTP in response (remove in production!)
    
    return Response({
        'success': True,
        'message': 'OTP sent successfully',
        'otp_code': otp.otp_code  # Remove in production!
    })


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_otp(request):
    serializer = OTPVerifySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    phone_number = serializer.validated_data['phone_number']
    otp_code = serializer.validated_data['otp_code']
    
    try:
        otp = OTPToken.objects.filter(
            phone_number=phone_number,
            is_verified=False
        ).latest('created_at')
        
        success, message = otp.verify(otp_code)
        
        if success:
            return Response({
                'success': True,
                'message': message,
                'phone_verified': True
            })
        else:
            return Response({
                'success': False,
                'message': message
            }, status=status.HTTP_400_BAD_REQUEST)
    
    except OTPToken.DoesNotExist:
        return Response({
            'success': False,
            'message': 'No OTP found for this phone number'
        }, status=status.HTTP_404_NOT_FOUND)
'''

AUTH_URLS = '''"""
Authentication URLs
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('phone/request-otp/', views.request_otp, name='request-otp'),
    path('phone/verify-otp/', views.verify_otp, name='verify-otp'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
]
'''

AUTH_ADMIN = '''"""
Authentication admin
"""

from django.contrib import admin
from .models import OTPToken, RefreshToken


@admin.register(OTPToken)
class OTPTokenAdmin(admin.ModelAdmin):
    list_display = ['phone_number', 'otp_code', 'is_verified', 'attempts', 'created_at', 'expires_at']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['phone_number']
    readonly_fields = ['created_at', 'expires_at']


@admin.register(RefreshToken)
class RefreshTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_blacklisted', 'created_at', 'expires_at']
    list_filter = ['is_blacklisted', 'created_at']
    search_fields = ['user__username', 'token']
    readonly_fields = ['created_at', 'expires_at']
'''

def create_file(path, content):
    """Create a file with content"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Created: {path}")

def main():
    print("🚀 Completing Django Backend Setup...")
    print("-" * 50)
    
    # Create authentication files
    create_file('apps/authentication/serializers.py', AUTHENTICATION_SERIALIZERS)
    create_file('apps/authentication/views.py', AUTH_VIEWS)
    create_file('apps/authentication/urls.py', AUTH_URLS)
    create_file('apps/authentication/admin.py', AUTH_ADMIN)
    create_file('apps/authentication/tasks.py', '# Celery tasks\\nfrom celery import shared_task\\n')
    
    print("-" * 50)
    print("✅ Setup complete!")
    print("\\nNext steps:")
    print("1. Create Chats and Feedback apps")
    print("2. Run: python manage.py makemigrations")
    print("3. Run: python manage.py migrate")
    print("4. Run: python manage.py createsuperuser")
    print("5. Run: python manage.py runserver")

if __name__ == '__main__':
    main()
'''

# Write the script
with open('backend/complete_auth_app.py', 'w') as f:
    f.write(quick_setup_content)

print("✅ Created setup script: backend/complete_auth_app.py")
print("\\n Run: python backend/complete_auth_app.py")

