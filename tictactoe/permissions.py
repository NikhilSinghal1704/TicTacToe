"""
Custom permissions for TicTacToe application.
"""
from rest_framework import permissions


class IsAuthenticatedOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow authenticated users to edit objects.
    """

    def has_permission(self, request, view):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to authenticated users.
        return request.user and request.user.is_authenticated


class IsRoomHost(permissions.BasePermission):
    """
    Custom permission to only allow room host to perform certain actions.
    """

    def has_object_permission(self, request, view, obj):
        # Check if user is the host of the room
        return str(obj.host_id) == str(request.user.id)


class IsGamePlayer(permissions.BasePermission):
    """
    Custom permission to only allow game players to make moves.
    """

    def has_object_permission(self, request, view, obj):
        # Check if user is one of the players in the game
        user_id = str(request.user.id)
        return user_id == str(obj.x_player) or user_id == str(obj.o_player)
