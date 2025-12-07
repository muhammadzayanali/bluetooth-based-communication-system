"""
Authentication models
"""

from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import uuid
import random


class OTPToken(models.Model):
    """Model for storing OTP tokens for phone verification"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone_number = models.CharField(max_length=20, db_index=True)
    otp_code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    attempts = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'otp_tokens'
        verbose_name = 'OTP Token'
        verbose_name_plural = 'OTP Tokens'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"OTP for {self.phone_number}"
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)
    
    @classmethod
    def generate_otp(cls, phone_number):
        """Generate a new OTP token"""
        # Invalidate previous OTPs
        cls.objects.filter(
            phone_number=phone_number,
            is_verified=False
        ).delete()
        
        # Generate 6-digit OTP
        otp_code = str(random.randint(100000, 999999))
        
        otp = cls.objects.create(
            phone_number=phone_number,
            otp_code=otp_code
        )
        return otp
    
    def is_expired(self):
        """Check if OTP is expired"""
        return timezone.now() > self.expires_at
    
    def verify(self, code):
        """Verify OTP code"""
        self.attempts += 1
        self.save()
        
        if self.attempts > 5:
            return False, "Too many attempts. Please request a new OTP."
        
        if self.is_expired():
            return False, "OTP has expired. Please request a new one."
        
        if self.otp_code == code:
            self.is_verified = True
            self.save()
            return True, "OTP verified successfully."
        
        return False, "Invalid OTP code."


class RefreshToken(models.Model):
    """Model for tracking refresh tokens"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='refresh_tokens'
    )
    token = models.CharField(max_length=500, unique=True)
    is_blacklisted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        db_table = 'refresh_tokens'
        verbose_name = 'Refresh Token'
        verbose_name_plural = 'Refresh Tokens'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Token for {self.user.username}"
    
    def is_expired(self):
        """Check if token is expired"""
        return timezone.now() > self.expires_at

