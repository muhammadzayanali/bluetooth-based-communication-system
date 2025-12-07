"""
Chat admin configuration
"""

from django.contrib import admin
from .models import Chat, Message


class MessageInline(admin.TabularInline):
    """Inline messages in chat admin"""
    model = Message
    extra = 0
    readonly_fields = ['sender', 'content', 'created_at', 'is_read']
    can_delete = False


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    """Admin for Chat model"""
    
    list_display = ['id', 'participant_list', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['participants__username']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [MessageInline]
    
    def participant_list(self, obj):
        """Display participants"""
        return ', '.join([u.username for u in obj.participants.all()])
    participant_list.short_description = 'Participants'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Admin for Message model"""
    
    list_display = [
        'sender', 'chat', 'content_preview',
        'is_read', 'created_at'
    ]
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'content']
    readonly_fields = ['created_at', 'read_at']
    ordering = ['-created_at']
    
    def content_preview(self, obj):
        """Show message preview"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

