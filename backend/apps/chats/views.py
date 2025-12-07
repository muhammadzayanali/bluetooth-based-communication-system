"""
Chat views
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Chat, Message
from .serializers import (
    ChatSerializer, MessageSerializer, CreateMessageSerializer
)


class ChatViewSet(viewsets.ModelViewSet):
    """ViewSet for Chat management"""
    
    serializer_class = ChatSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Get chats for current user"""
        return Chat.objects.filter(
            participants=self.request.user
        ).prefetch_related('participants', 'messages')
    
    def perform_create(self, serializer):
        """Create chat"""
        serializer.save()
    
    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        """Get all messages in a chat"""
        chat = self.get_object()
        messages = chat.messages.all().order_by('created_at')
        
        serializer = MessageSerializer(messages, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """Send a message in a chat"""
        chat = self.get_object()
        
        # Validate message
        message_serializer = CreateMessageSerializer(data=request.data)
        message_serializer.is_valid(raise_exception=True)
        
        # Create message
        message = Message.objects.create(
            chat=chat,
            sender=request.user,
            content=message_serializer.validated_data['content']
        )
        
        # Update chat timestamp
        chat.save(update_fields=['updated_at'])
        
        return Response(
            MessageSerializer(message).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark all messages in chat as read"""
        chat = self.get_object()
        
        # Mark messages from other users as read
        updated = chat.messages.filter(
            is_read=False
        ).exclude(sender=request.user).update(
            is_read=True,
            read_at=timezone.now()
        )
        
        return Response({
            'success': True,
            'messages_marked': updated
        })
    
    @action(detail=False, methods=['post'])
    def find_or_create(self, request):
        """Find existing chat with user or create new one"""
        other_user_id = request.data.get('user_id')
        
        if not other_user_id:
            return Response(
                {'error': 'user_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if chat already exists
        existing_chat = Chat.objects.filter(
            participants=request.user
        ).filter(
            participants__id=other_user_id
        ).first()
        
        if existing_chat:
            serializer = self.get_serializer(existing_chat)
            return Response({
                'success': True,
                'data': serializer.data,
                'created': False
            })
        
        # Create new chat
        chat = Chat.objects.create()
        chat.participants.add(request.user)
        
        from apps.users.models import User
        other_user = User.objects.get(id=other_user_id)
        chat.participants.add(other_user)
        
        serializer = self.get_serializer(chat)
        return Response({
            'success': True,
            'data': serializer.data,
            'created': True
        }, status=status.HTTP_201_CREATED)


from django.utils import timezone

