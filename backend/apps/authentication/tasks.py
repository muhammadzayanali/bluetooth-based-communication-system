"""
Authentication tasks
"""

from celery import shared_task
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


@shared_task
def cleanup_expired_tokens():
    """
    Clean up expired OTP tokens
    """
    from .models import OTPToken
    
    # Delete expired OTPs
    deleted_count = OTPToken.objects.filter(
        expires_at__lt=timezone.now()
    ).delete()[0]
    
    logger.info(f"Cleaned up {deleted_count} expired OTP tokens")
    return deleted_count


@shared_task
def send_otp_sms(phone_number, otp_code):
    """
    Send OTP via SMS
    TODO: Integrate with SMS service (Twilio, AWS SNS, etc.)
    """
    # For development, just log it
    logger.info(f"Sending OTP {otp_code} to {phone_number}")
    
    # TODO: Implement actual SMS sending
    # Example with Twilio:
    # from twilio.rest import Client
    # client = Client(account_sid, auth_token)
    # client.messages.create(
    #     body=f'Your Com Tool verification code is: {otp_code}',
    #     from_='+1234567890',
    #     to=phone_number
    # )
    
    return True

