"""
Feedback serializers
"""

from rest_framework import serializers
from .models import ContactForm, AppRating
from apps.users.serializers import UserSerializer


class ContactFormSerializer(serializers.ModelSerializer):
    """Serializer for Contact Form"""
    
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = ContactForm
        fields = [
            'id', 'user', 'first_name', 'last_name',
            'email', 'subject', 'message', 'status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'status', 'created_at', 'updated_at']
    
    def validate_email(self, value):
        """Validate email format"""
        return value.lower()


class CreateContactFormSerializer(serializers.Serializer):
    """Simplified serializer for creating contact forms"""
    
    first_name = serializers.CharField(max_length=100, required=True)
    last_name = serializers.CharField(max_length=100, required=True)
    subject = serializers.CharField(max_length=200, required=True)
    message = serializers.CharField(required=True)
    email = serializers.EmailField(required=False)
    
    def validate_first_name(self, value):
        """Trim and validate first name"""
        return value.strip()
    
    def validate_last_name(self, value):
        """Trim and validate last name"""
        return value.strip()
    
    def validate_message(self, value):
        """Validate message"""
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError(
                "Message must be at least 10 characters long"
            )
        return value


class AppRatingSerializer(serializers.ModelSerializer):
    """Serializer for App Rating"""
    
    user = UserSerializer(read_only=True)
    average_rating = serializers.ReadOnlyField()
    
    class Meta:
        model = AppRating
        fields = [
            'id', 'user', 'responsive_rating',
            'online_messages_rating', 'offline_messages_rating',
            'recommendation_rating', 'overall_rating',
            'average_rating', 'review_text',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def validate(self, attrs):
        """Validate all ratings are between 1-5"""
        rating_fields = [
            'responsive_rating', 'online_messages_rating',
            'offline_messages_rating', 'recommendation_rating',
            'overall_rating'
        ]
        
        for field in rating_fields:
            if field in attrs:
                value = attrs[field]
                if value < 1 or value > 5:
                    raise serializers.ValidationError({
                        field: f"Rating must be between 1 and 5"
                    })
        
        return attrs


class CreateAppRatingSerializer(serializers.Serializer):
    """Simplified serializer for creating app ratings"""
    
    responsive_rating = serializers.FloatField(min_value=1.0, max_value=5.0, required=True)
    online_messages_rating = serializers.FloatField(min_value=1.0, max_value=5.0, required=True)
    offline_messages_rating = serializers.FloatField(min_value=1.0, max_value=5.0, required=True)
    recommendation_rating = serializers.FloatField(min_value=1.0, max_value=5.0, required=True)
    overall_rating = serializers.FloatField(min_value=1.0, max_value=5.0, required=True)
    review_text = serializers.CharField(required=False, allow_blank=True)

