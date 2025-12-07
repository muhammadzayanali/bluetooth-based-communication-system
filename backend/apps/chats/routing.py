"""
WebSocket routing for real-time chat
"""

from django.urls import re_path
# from . import consumers

# WebSocket URL patterns
websocket_urlpatterns = [
    # Uncomment when consumers are implemented
    # re_path(r'ws/chat/(?P<chat_id>[^/]+)/$', consumers.ChatConsumer.as_asgi()),
]

# Note: To implement real-time chat with WebSocket:
# 1. Create consumers.py with ChatConsumer
# 2. Uncomment the URL pattern above
# 3. Use channels for real-time message delivery

