"""
Feedback URLs
"""

from django.urls import path
from . import views

urlpatterns = [
    # Contact Forms
    path('contact/', views.submit_contact_form, name='submit-contact'),
    path('contact/my/', views.my_contact_forms, name='my-contact-forms'),
    
    # Ratings
    path('rating/', views.submit_rating, name='submit-rating'),
    path('rating/my/', views.my_rating, name='my-rating'),
    path('rating/averages/', views.average_ratings, name='average-ratings'),
]

