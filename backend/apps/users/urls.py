"""
URLs for Users app
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, UserDeviceViewSet, BlockedUserViewSet

router = DefaultRouter()
router.register(r'', UserViewSet, basename='user')
router.register(r'devices', UserDeviceViewSet, basename='user-device')
router.register(r'blocked', BlockedUserViewSet, basename='blocked-user')

urlpatterns = [
    path('', include(router.urls)),
]

