"""
Signals for Users app
"""

from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from .models import User
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=User)
def user_post_save(sender, instance, created, **kwargs):
    """
    Handle post-save signal for User model
    """
    if created:
        logger.info(f"New user created: {instance.username} ({instance.id})")
        # You can add more logic here, like:
        # - Send welcome email
        # - Create user profile
        # - Send notification to admins
    else:
        logger.info(f"User updated: {instance.username} ({instance.id})")


@receiver(pre_delete, sender=User)
def user_pre_delete(sender, instance, **kwargs):
    """
    Handle pre-delete signal for User model
    """
    logger.info(f"User deleted: {instance.username} ({instance.id})")
    
    # Delete profile image if exists
    if instance.profile_image:
        instance.profile_image.delete(save=False)

