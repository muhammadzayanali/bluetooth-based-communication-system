"""
Views for User management
"""

from rest_framework import viewsets, status, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import User, UserDevice, BlockedUser
from .serializers import (
    UserSerializer, UserUpdateSerializer, PasswordChangeSerializer,
    UserStatusSerializer, UserDeviceSerializer, BlockedUserSerializer,
    UserSearchSerializer
)
from .permissions import IsOwnerOrReadOnly


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for User management
    """
    queryset = User.objects.filter(is_active=True)
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        """Return appropriate serializer class"""
        if self.action == 'update' or self.action == 'partial_update':
            return UserUpdateSerializer
        return UserSerializer
    
    def get_permissions(self):
        """Set permissions for different actions"""
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsOwnerOrReadOnly()]
        return [permissions.IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        """Update current user profile"""
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Change user password"""
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        # Set new password
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        
        return Response({
            'success': True,
            'message': 'Password changed successfully'
        })
    
    @action(detail=False, methods=['patch'])
    def update_status(self, request):
        """Update user online/offline status"""
        serializer = UserStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.status = serializer.validated_data['status']
        
        if user.status == User.Status.ONLINE:
            user.set_online()
        else:
            user.set_offline()
        
        return Response({
            'success': True,
            'status': user.status
        })
    
    @action(detail=False, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def upload_profile_image(self, request):
        """Upload profile image"""
        if 'profile_image' not in request.FILES:
            return Response(
                {'error': 'No image file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = request.user
        user.profile_image = request.FILES['profile_image']
        user.save()
        
        serializer = self.get_serializer(user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['delete'])
    def delete_profile_image(self, request):
        """Delete profile image"""
        user = request.user
        if user.profile_image:
            user.profile_image.delete()
            user.save()
        
        return Response({
            'success': True,
            'message': 'Profile image deleted'
        })
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search users by username or email"""
        search_serializer = UserSearchSerializer(data=request.query_params)
        search_serializer.is_valid(raise_exception=True)
        
        query = search_serializer.validated_data['query']
        
        # Search users
        users = self.queryset.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)[:20]
        
        serializer = self.get_serializer(users, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def online_users(self, request):
        """Get list of online users"""
        online_users = self.queryset.filter(
            status=User.Status.ONLINE
        ).exclude(id=request.user.id)
        
        serializer = self.get_serializer(online_users, many=True)
        return Response(serializer.data)


class UserDeviceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing user devices"""
    
    serializer_class = UserDeviceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Get devices for current user"""
        return UserDevice.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Create device for current user"""
        serializer.save(user=self.request.user)


class BlockedUserViewSet(viewsets.ModelViewSet):
    """ViewSet for managing blocked users"""
    
    serializer_class = BlockedUserSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'delete']
    
    def get_queryset(self):
        """Get blocked users for current user"""
        return BlockedUser.objects.filter(blocker=self.request.user)
    
    def perform_create(self, serializer):
        """Block a user"""
        serializer.save()
    
    @action(detail=True, methods=['delete'])
    def unblock(self, request, pk=None):
        """Unblock a user"""
        blocked_user = self.get_object()
        blocked_user.delete()
        return Response({
            'success': True,
            'message': 'User unblocked successfully'
        })

