"""
Celery tasks for Users app
"""

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task
def update_user_statistics():
    """
    Update user statistics daily
    This can include:
    - Calculating active users
    - Updating user scores
    - Cleaning up inactive users
    """
    from .models import User
    
    # Mark users as offline if they haven't been seen in 5 minutes
    threshold = timezone.now() - timedelta(minutes=5)
    
    offline_count = User.objects.filter(
        status=User.Status.ONLINE,
        last_seen__lt=threshold
    ).update(status=User.Status.OFFLINE)
    
    logger.info(f"Marked {offline_count} users as offline")
    return offline_count


@shared_task
def cleanup_inactive_devices():
    """
    Clean up inactive user devices
    """
    from .models import UserDevice
    
    # Delete devices that haven't been active in 90 days
    threshold = timezone.now() - timedelta(days=90)
    
    deleted_count = UserDevice.objects.filter(
        last_active__lt=threshold
    ).delete()[0]
    
    logger.info(f"Deleted {deleted_count} inactive devices")
    return deleted_count

