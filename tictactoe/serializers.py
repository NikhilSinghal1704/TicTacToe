"""
Serializers for TicTacToe application.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import Room, Game


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2')
        extra_kwargs = {
            'email': {'required': True}
        }

    def validate(self, attrs):
        """Validate that passwords match."""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        return attrs

    def create(self, validated_data):
        """Create and return a new user."""
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details."""
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'date_joined')
        read_only_fields = ('id', 'date_joined')


class RoomSerializer(serializers.ModelSerializer):
    """Serializer for Room model."""
    player_count = serializers.SerializerMethodField()
    has_space = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = [
            'id', 'code', 'created_at', 'host_id', 
            'players', 'player_count', 'has_space', 'last_activity'
        ]
        read_only_fields = ['id', 'code', 'created_at', 'last_activity']

    def get_player_count(self, obj):
        """Return the number of players in the room."""
        return len(obj.players) if obj.players else 0

    def get_has_space(self, obj):
        """Return whether the room has space for more players."""
        return obj.has_space()


class GameSerializer(serializers.ModelSerializer):
    """Serializer for Game model."""
    room_code = serializers.CharField(source='room.code', read_only=True)
    current_turn = serializers.SerializerMethodField()
    move_count = serializers.SerializerMethodField()

    class Meta:
        model = Game
        fields = [
            'id', 'room', 'room_code', 'x_player', 'o_player',
            'board', 'created_at', 'finished', 'winner',
            'current_turn', 'move_count'
        ]
        read_only_fields = ['id', 'created_at']

    def get_current_turn(self, obj):
        """Return whose turn it is."""
        if obj.finished:
            return None
        moves_played = len([cell for cell in obj.board if cell])
        return "X" if moves_played % 2 == 0 else "O"

    def get_move_count(self, obj):
        """Return the number of moves played."""
        return len([cell for cell in obj.board if cell])

    def validate_board(self, value):
        """Validate the board has exactly 9 cells."""
        if not isinstance(value, list) or len(value) != 9:
            raise serializers.ValidationError(
                "Board must be a list of exactly 9 elements."
            )
        return value


class MakeMoveSerializer(serializers.Serializer):
    """Serializer for making a move in the game."""
    index = serializers.IntegerField(min_value=0, max_value=8)

    def validate_index(self, value):
        """Validate the move index."""
        if value < 0 or value > 8:
            raise serializers.ValidationError("Index must be between 0 and 8.")
        return value