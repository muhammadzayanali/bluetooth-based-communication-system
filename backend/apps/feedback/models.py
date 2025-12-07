"""
Feedback models
"""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class ContactForm(models.Model):
    """Contact form submissions"""
    
    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='contact_forms'
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'contact_forms'
        verbose_name = 'Contact Form'
        verbose_name_plural = 'Contact Forms'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject} - {self.first_name} {self.last_name}"


class AppRating(models.Model):
    """App ratings and reviews"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ratings'
    )
    
    # Rating categories (1-5 scale)
    responsive_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="How responsive is the app?"
    )
    online_messages_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Quality of online messaging"
    )
    offline_messages_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Quality of offline (Bluetooth) messaging"
    )
    recommendation_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Would you recommend this app?"
    )
    overall_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Overall rating"
    )
    
    # Optional review text
    review_text = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'app_ratings'
        verbose_name = 'App Rating'
        verbose_name_plural = 'App Ratings'
        ordering = ['-created_at']
        # One rating per user
        unique_together = ['user']
    
    def __str__(self):
        return f"{self.user.username} - {self.overall_rating}/5"
    
    @property
    def average_rating(self):
        """Calculate average rating"""
        return (
            self.responsive_rating +
            self.online_messages_rating +
            self.offline_messages_rating +
            self.recommendation_rating +
            self.overall_rating
        ) / 5

