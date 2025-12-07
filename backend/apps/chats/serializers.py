"""
Chat serializers
"""

from rest_framework import serializers
from .models import Chat, Message
from apps.users.serializers import UserSerializer


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model"""
    
    sender = UserSerializer(read_only=True)
    sender_id = serializers.UUIDField(write_only=True, required=False)
    
    class Meta:
        model = Message
        fields = [
            'id', 'chat', 'sender', 'sender_id',
            'content', 'is_read', 'created_at', 'read_at'
        ]
        read_only_fields = ['id', 'sender', 'created_at', 'read_at']
    
    def create(self, validated_data):
        """Create message"""
        # Remove sender_id if present (sender set in view)
        validated_data.pop('sender_id', None)
        return super().create(validated_data)


class ChatSerializer(serializers.ModelSerializer):
    """Serializer for Chat model"""
    
    participants = UserSerializer(many=True, read_only=True)
    participant_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False
    )
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Chat
        fields = [
            'id', 'participants', 'participant_ids',
            'last_message', 'unread_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_last_message(self, obj):
        """Get last message in chat"""
        last_msg = obj.messages.order_by('-created_at').first()
        if last_msg:
            return MessageSerializer(last_msg).data
        return None
    
    def get_unread_count(self, obj):
        """Get unread message count for current user"""
        request = self.context.get('request')
        if request and request.user:
            return obj.messages.filter(
                is_read=False
            ).exclude(sender=request.user).count()
        return 0
    
    def create(self, validated_data):
        """Create chat with participants"""
        participant_ids = validated_data.pop('participant_ids', [])
        chat = Chat.objects.create()
        
        # Add current user
        request = self.context.get('request')
        if request and request.user:
            chat.participants.add(request.user)
        
        # Add other participants
        if participant_ids:
            from apps.users.models import User
            participants = User.objects.filter(id__in=participant_ids)
            chat.participants.add(*participants)
        
        return chat


class CreateMessageSerializer(serializers.Serializer):
    """Serializer for creating messages"""
    
    content = serializers.CharField(required=True, max_length=5000)
    
    def validate_content(self, value):
        """Validate message content"""
        if not value.strip():
            raise serializers.ValidationError("Message content cannot be empty")
        return value.strip()

