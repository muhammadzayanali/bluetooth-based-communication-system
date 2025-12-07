"""
Authentication admin configuration
"""

from django.contrib import admin
from .models import OTPToken, RefreshToken


@admin.register(OTPToken)
class OTPTokenAdmin(admin.ModelAdmin):
    """Admin for OTP Tokens"""
    
    list_display = [
        'phone_number', 'otp_code', 'is_verified',
        'attempts', 'created_at', 'expires_at'
    ]
    list_filter = ['is_verified', 'created_at']
    search_fields = ['phone_number']
    readonly_fields = ['created_at', 'expires_at']
    ordering = ['-created_at']


@admin.register(RefreshToken)
class RefreshTokenAdmin(admin.ModelAdmin):
    """Admin for Refresh Tokens"""
    
    list_display = [
        'user', 'is_blacklisted', 'created_at', 'expires_at'
    ]
    list_filter = ['is_blacklisted', 'created_at']
    search_fields = ['user__username', 'token']
    readonly_fields = ['created_at', 'expires_at']
    ordering = ['-created_at']

