"""
Feedback admin configuration
"""

from django.contrib import admin
from .models import ContactForm, AppRating


@admin.register(ContactForm)
class ContactFormAdmin(admin.ModelAdmin):
    """Admin for Contact Forms"""
    
    list_display = [
        'subject', 'first_name', 'last_name',
        'email', 'status', 'created_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['subject', 'first_name', 'last_name', 'email', 'message']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('user', 'first_name', 'last_name', 'email')
        }),
        ('Message Details', {
            'fields': ('subject', 'message', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AppRating)
class AppRatingAdmin(admin.ModelAdmin):
    """Admin for App Ratings"""
    
    list_display = [
        'user', 'overall_rating', 'average_rating',
        'responsive_rating', 'online_messages_rating',
        'offline_messages_rating', 'recommendation_rating',
        'created_at'
    ]
    list_filter = ['created_at', 'overall_rating']
    search_fields = ['user__username', 'review_text']
    readonly_fields = ['created_at', 'updated_at', 'average_rating']
    ordering = ['-created_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Ratings', {
            'fields': (
                'responsive_rating', 'online_messages_rating',
                'offline_messages_rating', 'recommendation_rating',
                'overall_rating', 'average_rating'
            )
        }),
        ('Review', {
            'fields': ('review_text',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

