"""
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
    """Serializer for user registration"""
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = (
            'username', 'email', 'phone_number',
            'password', 'password2', 'first_name', 'last_name'
        )
    
    def validate(self, attrs):
        """Validate passwords match"""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({
                "password": "Passwords don't match."
            })
        
        # Validate at least email or phone
        if not attrs.get('email') and not attrs.get('phone_number'):
            raise serializers.ValidationError(
                "Either email or phone number is required"
            )
        
        return attrs
    
    def create(self, validated_data):
        """Create new user"""
        validated_data.pop('password2')
        password = validated_data.pop('password')
        
        # Determine auth type
        if validated_data.get('phone_number'):
            validated_data['auth_type'] = User.AuthType.PHONE
        else:
            validated_data['auth_type'] = User.AuthType.EMAIL
        
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    
    username = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    phone_number = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """Validate and authenticate user"""
        username = attrs.get('username')
        email = attrs.get('email')
        phone_number = attrs.get('phone_number')
        password = attrs.get('password')
        
        if not (username or email or phone_number):
            raise serializers.ValidationError(
                "Must provide username, email, or phone number"
            )
        
        # Find user
        user = None
        if username:
            user = User.objects.filter(username=username).first()
        elif email:
            user = User.objects.filter(email=email).first()
        elif phone_number:
            user = User.objects.filter(phone_number=phone_number).first()
        
        # Authenticate
        if user and user.check_password(password):
            if not user.is_active:
                raise serializers.ValidationError("User account is disabled.")
            attrs['user'] = user
            return attrs
        
        raise serializers.ValidationError("Invalid credentials.")


class OTPRequestSerializer(serializers.Serializer):
    """Serializer for OTP request"""
    
    phone_number = serializers.CharField(required=True)
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        if not value.startswith('+'):
            raise serializers.ValidationError(
                "Phone number must include country code (e.g., +1234567890)"
            )
        return value


class OTPVerifySerializer(serializers.Serializer):
    """Serializer for OTP verification"""
    
    phone_number = serializers.CharField(required=True)
    otp_code = serializers.CharField(required=True, max_length=6, min_length=6)
    
    def validate_otp_code(self, value):
        """Validate OTP code is numeric"""
        if not value.isdigit():
            raise serializers.ValidationError("OTP must be 6 digits")
        return value

