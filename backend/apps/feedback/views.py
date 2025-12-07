"""
Feedback views
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import ContactForm, AppRating
from .serializers import (
    ContactFormSerializer, CreateContactFormSerializer,
    AppRatingSerializer, CreateAppRatingSerializer
)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_contact_form(request):
    """Submit a contact form"""
    serializer = CreateContactFormSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    # Get email from user or request data
    email = serializer.validated_data.get('email', request.user.email)
    
    # Create contact form
    contact_form = ContactForm.objects.create(
        user=request.user,
        first_name=serializer.validated_data['first_name'],
        last_name=serializer.validated_data['last_name'],
        email=email,
        subject=serializer.validated_data['subject'],
        message=serializer.validated_data['message']
    )
    
    return Response({
        'success': True,
        'message': 'Contact form submitted successfully',
        'data': ContactFormSerializer(contact_form).data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_contact_forms(request):
    """Get all contact forms submitted by the user"""
    forms = ContactForm.objects.filter(user=request.user)
    serializer = ContactFormSerializer(forms, many=True)
    
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_rating(request):
    """Submit or update app rating"""
    serializer = CreateAppRatingSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    # Check if user already has a rating
    rating, created = AppRating.objects.update_or_create(
        user=request.user,
        defaults={
            'responsive_rating': serializer.validated_data['responsive_rating'],
            'online_messages_rating': serializer.validated_data['online_messages_rating'],
            'offline_messages_rating': serializer.validated_data['offline_messages_rating'],
            'recommendation_rating': serializer.validated_data['recommendation_rating'],
            'overall_rating': serializer.validated_data['overall_rating'],
            'review_text': serializer.validated_data.get('review_text', '')
        }
    )
    
    return Response({
        'success': True,
        'message': 'Rating submitted successfully' if created else 'Rating updated successfully',
        'data': AppRatingSerializer(rating).data
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_rating(request):
    """Get current user's rating"""
    try:
        rating = AppRating.objects.get(user=request.user)
        serializer = AppRatingSerializer(rating)
        return Response({
            'success': True,
            'data': serializer.data
        })
    except AppRating.DoesNotExist:
        return Response({
            'success': False,
            'message': 'No rating found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def average_ratings(request):
    """Get average ratings across all users"""
    from django.db.models import Avg
    
    averages = AppRating.objects.aggregate(
        responsive=Avg('responsive_rating'),
        online_messages=Avg('online_messages_rating'),
        offline_messages=Avg('offline_messages_rating'),
        recommendation=Avg('recommendation_rating'),
        overall=Avg('overall_rating')
    )
    
    total_ratings = AppRating.objects.count()
    
    return Response({
        'success': True,
        'data': {
            'averages': averages,
            'total_ratings': total_ratings
        }
    })

