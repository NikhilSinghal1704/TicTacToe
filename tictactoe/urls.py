"""
URL configuration for TicTacToe application.
"""
from django.urls import re_path, path
from . import consumers
from .views import (
    # Authentication
    UserRegistrationView,
    UserLoginView,
    UserLogoutView,
    UserProfileView,
    # Room Management
    RoomCreateView,
    RoomDetailView,
    RoomJoinView,
    RoomLeaveView,
    RoomDeleteView,
    RoomListView,
    # Game Logic
    GameStartView,
    GameDetailView,
    GameMakeMoveView,
    GameHistoryView,
    GameActiveView,
)


urlpatterns = [
    # Authentication endpoints
    path('auth/register/', UserRegistrationView.as_view(), name='auth-register'),
    path('auth/login/', UserLoginView.as_view(), name='auth-login'),
    path('auth/logout/', UserLogoutView.as_view(), name='auth-logout'),
    path('auth/profile/', UserProfileView.as_view(), name='auth-profile'),
    
    # Room management endpoints
    path('rooms/', RoomListView.as_view(), name='room-list'),
    path('rooms/create/', RoomCreateView.as_view(), name='room-create'),
    path('rooms/<str:code>/', RoomDetailView.as_view(), name='room-detail'),
    path('rooms/<str:code>/join/', RoomJoinView.as_view(), name='room-join'),
    path('rooms/<str:code>/leave/', RoomLeaveView.as_view(), name='room-leave'),
    path('rooms/<str:code>/delete/', RoomDeleteView.as_view(), name='room-delete'),
    
    # Game endpoints
    path('rooms/<str:code>/start-game/', GameStartView.as_view(), name='game-start'),
    path('rooms/<str:code>/active-game/', GameActiveView.as_view(), name='game-active'),
    path('rooms/<str:code>/history/', GameHistoryView.as_view(), name='game-history'),
    path('games/<int:game_id>/', GameDetailView.as_view(), name='game-detail'),
    path('games/<int:game_id>/move/', GameMakeMoveView.as_view(), name='game-move'),
]

websocket_urlpatterns = [
    re_path(r"ws/tictactoe/(?P<room_code>\w+)/$", consumers.TicTacToeConsumer.as_asgi()),
]
