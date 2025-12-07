"""
Admin configuration for Users app
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, UserDevice, BlockedUser


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model"""
    
    list_display = [
        'username', 'email', 'phone_number', 'full_name',
        'status_badge', 'auth_type', 'is_active', 'date_joined'
    ]
    list_filter = [
        'status', 'auth_type', 'is_active', 'is_staff',
        'is_superuser', 'date_joined'
    ]
    search_fields = ['username', 'email', 'phone_number', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('username', 'email', 'phone_number', 'password')
        }),
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'bio', 'profile_image')
        }),
        ('Authentication', {
            'fields': (
                'auth_type', 'is_phone_verified', 'is_email_verified'
            )
        }),
        ('Status', {
            'fields': ('status', 'last_seen')
        }),
        ('Permissions', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions'
            )
        }),
        ('Important Dates', {
            'fields': ('date_joined', 'updated_at', 'last_login')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'phone_number',
                'password1', 'password2', 'is_staff', 'is_superuser'
            ),
        }),
    )
    
    readonly_fields = ['date_joined', 'updated_at', 'last_login', 'last_seen']
    
    def status_badge(self, obj):
        """Display status as colored badge"""
        colors = {
            'ONLINE': 'green',
            'OFFLINE': 'gray',
            'AWAY': 'orange'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; '
            'padding: 3px 10px; border-radius: 3px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'


@admin.register(UserDevice)
class UserDeviceAdmin(admin.ModelAdmin):
    """Admin configuration for UserDevice model"""
    
    list_display = [
        'user', 'device_type', 'device_id',
        'is_active', 'last_active', 'created_at'
    ]
    list_filter = ['device_type', 'is_active', 'created_at']
    search_fields = ['user__username', 'device_id', 'fcm_token']
    ordering = ['-last_active']
    readonly_fields = ['created_at', 'last_active']


@admin.register(BlockedUser)
class BlockedUserAdmin(admin.ModelAdmin):
    """Admin configuration for BlockedUser model"""
    
    list_display = ['blocker', 'blocked', 'created_at']
    list_filter = ['created_at']
    search_fields = ['blocker__username', 'blocked__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

