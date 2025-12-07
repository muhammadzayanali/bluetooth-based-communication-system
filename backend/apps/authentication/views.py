"""
Authentication views
"""

from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from apps.users.serializers import UserSerializer
from .serializers import (
    RegisterSerializer, LoginSerializer,
    OTPRequestSerializer, OTPVerifySerializer
)
from .models import OTPToken


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """Register a new user with email or phone"""
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    
    # Generate JWT tokens
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'success': True,
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """Login user and return JWT tokens"""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = serializer.validated_data['user']
    
    # Set user online
    user.set_online()
    
    # Generate JWT tokens
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'success': True,
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout(request):
    """Logout user and set status to offline"""
    try:
        # Set user offline
        request.user.set_offline()
        
        return Response({
            'success': True,
            'message': 'Logged out successfully'
        })
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_otp(request):
    """Request OTP for phone verification"""
    serializer = OTPRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    phone_number = serializer.validated_data['phone_number']
    
    # Generate OTP
    otp = OTPToken.generate_otp(phone_number)
    
    # TODO: Send OTP via SMS service (Twilio, AWS SNS, etc.)
    # For development, we'll return the OTP in response
    # REMOVE THIS IN PRODUCTION!
    
    return Response({
        'success': True,
        'message': 'OTP sent successfully',
        'otp_code': otp.otp_code,  # REMOVE IN PRODUCTION!
        'expires_in': '10 minutes'
    })


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_otp(request):
    """Verify OTP code"""
    serializer = OTPVerifySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    phone_number = serializer.validated_data['phone_number']
    otp_code = serializer.validated_data['otp_code']
    
    try:
        # Get latest OTP for this phone number
        otp = OTPToken.objects.filter(
            phone_number=phone_number,
            is_verified=False
        ).latest('created_at')
        
        # Verify OTP
        success, message = otp.verify(otp_code)
        
        if success:
            return Response({
                'success': True,
                'message': message,
                'phone_verified': True
            })
        else:
            return Response({
                'success': False,
                'message': message
            }, status=status.HTTP_400_BAD_REQUEST)
    
    except OTPToken.DoesNotExist:
        return Response({
            'success': False,
            'message': 'No OTP found for this phone number. Please request a new OTP.'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'Verification error: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)

