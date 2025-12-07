"""
Serializers for User models
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, UserDevice, BlockedUser


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    full_name = serializers.ReadOnlyField()
    is_online = serializers.ReadOnlyField()
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone_number',
            'first_name', 'last_name', 'full_name', 'bio',
            'profile_image', 'profile_image_url',
            'status', 'is_online', 'last_seen',
            'auth_type', 'is_phone_verified', 'is_email_verified',
            'date_joined'
        ]
        read_only_fields = ['id', 'date_joined', 'auth_type']
    
    def get_profile_image_url(self, obj):
        """Get full URL for profile image"""
        if obj.profile_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users"""
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'phone_number',
            'first_name', 'last_name',
            'password', 'password2'
        ]
    
    def validate(self, attrs):
        """Validate passwords match"""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({
                "password": "Password fields didn't match."
            })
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


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    
    class Meta:
        model = User
        fields = [
            'username', 'first_name', 'last_name',
            'bio', 'profile_image'
        ]
    
    def validate_username(self, value):
        """Validate username is unique"""
        user = self.context['request'].user
        if User.objects.exclude(pk=user.pk).filter(username=value).exists():
            raise serializers.ValidationError("Username is already taken.")
        return value


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for changing password"""
    
    old_password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate passwords"""
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({
                "new_password": "Password fields didn't match."
            })
        return attrs
    
    def validate_old_password(self, value):
        """Validate old password is correct"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value


class UserStatusSerializer(serializers.Serializer):
    """Serializer for updating user status"""
    
    status = serializers.ChoiceField(choices=User.Status.choices)


class UserDeviceSerializer(serializers.ModelSerializer):
    """Serializer for User Device"""
    
    class Meta:
        model = UserDevice
        fields = [
            'id', 'device_type', 'device_id',
            'fcm_token', 'is_active', 'last_active'
        ]
        read_only_fields = ['id', 'last_active']


class BlockedUserSerializer(serializers.ModelSerializer):
    """Serializer for Blocked User"""
    
    blocker = UserSerializer(read_only=True)
    blocked = UserSerializer(read_only=True)
    blocked_user_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = BlockedUser
        fields = [
            'id', 'blocker', 'blocked', 'blocked_user_id',
            'reason', 'created_at'
        ]
        read_only_fields = ['id', 'blocker', 'blocked', 'created_at']
    
    def create(self, validated_data):
        """Create blocked user record"""
        blocked_user_id = validated_data.pop('blocked_user_id')
        blocked_user = User.objects.get(id=blocked_user_id)
        
        blocker = self.context['request'].user
        
        blocked, created = BlockedUser.objects.get_or_create(
            blocker=blocker,
            blocked=blocked_user,
            defaults=validated_data
        )
        return blocked


class UserSearchSerializer(serializers.Serializer):
    """Serializer for user search"""
    
    query = serializers.CharField(required=True, min_length=2)

