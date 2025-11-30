"""
Views for TicTacToe application.
Handles all REST API endpoints for authentication and game logic.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta

from .models import Room, Game
from .serializers import (
    UserRegistrationSerializer,
    UserSerializer,
    RoomSerializer,
    GameSerializer,
    MakeMoveSerializer
)
from .permissions import IsRoomHost, IsGamePlayer
from .websocket_utils import (
    broadcast_game_started,
    broadcast_game_updated,
    broadcast_room_updated
)


# ==========================
# Authentication Views
# ==========================

class UserRegistrationView(APIView):
    """
    Register a new user.
    POST: {"username": "user", "email": "user@example.com", "password": "pass", "password2": "pass"}
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key,
                'message': 'User registered successfully'
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(APIView):
    """
    Login user and return auth token.
    POST: {"username": "user", "password": "pass"}
    """
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {'error': 'Please provide both username and password'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)
        
        if user is not None:
            login(request, user)
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key,
                'message': 'Login successful'
            }, status=status.HTTP_200_OK)
        
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )


class UserLogoutView(APIView):
    """
    Logout user and delete auth token.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # Delete the user's token
            request.user.auth_token.delete()
            logout(request)
            return Response(
                {'message': 'Logout successful'},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserProfileView(APIView):
    """
    Get or update user profile.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==========================
# Room Management Views
# ==========================

class RoomCreateView(APIView):
    """
    Create a new room with authenticated user as host.
    POST: {} (no body required)
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        room = Room.objects.create(
            host_id=str(request.user.id),
            players=[str(request.user.id)]
        )
        serializer = RoomSerializer(room)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RoomDetailView(APIView):
    """
    Get room details by code.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, code):
        try:
            room = Room.objects.get(code=code)
            serializer = RoomSerializer(room)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class RoomJoinView(APIView):
    """
    Join an existing room.
    POST /api/rooms/{code}/join/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        try:
            room = Room.objects.get(code=code)
            user_id = str(request.user.id)

            if user_id in room.players:
                return Response(
                    {'message': 'Already in room', 'room': RoomSerializer(room).data},
                    status=status.HTTP_200_OK
                )

            if not room.has_space():
                return Response(
                    {'error': 'Room is full'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            success = room.add_player(user_id)
            if success:
                # Broadcast room update
                broadcast_room_updated(code, room)
                
                return Response(
                    {'message': 'Joined room successfully', 'room': RoomSerializer(room).data},
                    status=status.HTTP_200_OK
                )
            
            return Response(
                {'error': 'Failed to join room'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class RoomLeaveView(APIView):
    """
    Leave a room.
    POST /api/rooms/{code}/leave/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        try:
            room = Room.objects.get(code=code)
            user_id = str(request.user.id)

            if user_id not in room.players:
                return Response(
                    {'error': 'Not in this room'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            room.remove_player(user_id)
            
            # Delete room if empty
            if not room.players:
                room.delete()
                return Response(
                    {'message': 'Left room and room was deleted'},
                    status=status.HTTP_200_OK
                )
            
            # Broadcast room update
            broadcast_room_updated(code, room)

            return Response(
                {'message': 'Left room successfully'},
                status=status.HTTP_200_OK
            )
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class RoomDeleteView(APIView):
    """
    Delete a room (only host can delete).
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, code):
        try:
            room = Room.objects.get(code=code)
            
            if str(room.host_id) != str(request.user.id):
                return Response(
                    {'error': 'Only host can delete room'},
                    status=status.HTTP_403_FORBIDDEN
                )

            room.delete()
            return Response(
                {'message': f'Room {code} deleted successfully'},
                status=status.HTTP_200_OK
            )
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class RoomListView(generics.ListAPIView):
    """
    List all active rooms (updated in last 30 minutes).
    """
    permission_classes = [IsAuthenticated]
    serializer_class = RoomSerializer

    def get_queryset(self):
        # Only show rooms active in last 30 minutes
        threshold = timezone.now() - timedelta(minutes=30)
        return Room.objects.filter(last_activity__gte=threshold).order_by('-last_activity')


# ==========================
# Game Logic Views
# ==========================

class GameStartView(APIView):
    """
    Start a new game in a room (only host can start).
    POST /api/rooms/{code}/start-game/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        try:
            room = Room.objects.get(code=code)
            user_id = str(request.user.id)

            # Only host can start
            if str(room.host_id) != user_id:
                return Response(
                    {'error': 'Only host can start game'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # Need exactly 2 players
            if len(room.players) != 2:
                return Response(
                    {'error': 'Need exactly 2 players to start'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check if there's already an active game
            active_game = room.games.filter(finished=False).first()
            if active_game:
                return Response(
                    {'error': 'Game already in progress', 'game': GameSerializer(active_game).data},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Create new game
            game = Game.create_game(room, room.players)
            
            # Broadcast game started
            broadcast_game_started(code, game)
            
            return Response(
                {'message': 'Game started', 'game': GameSerializer(game).data},
                status=status.HTTP_201_CREATED
            )
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class GameDetailView(APIView):
    """
    Get details of a specific game.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, game_id):
        try:
            game = Game.objects.get(id=game_id)
            user_id = str(request.user.id)

            # Only players in the game can view it
            if user_id not in [str(game.x_player), str(game.o_player)]:
                return Response(
                    {'error': 'Not authorized to view this game'},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer = GameSerializer(game)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Game.DoesNotExist:
            return Response(
                {'error': 'Game not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class GameMakeMoveView(APIView):
    """
    Make a move in a game.
    POST /api/games/{game_id}/move/
    Body: {"index": 0-8}
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, game_id):
        try:
            game = Game.objects.get(id=game_id)
            user_id = str(request.user.id)

            # Validate request data
            serializer = MakeMoveSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            index = serializer.validated_data['index']

            # Check if game is finished
            if game.finished:
                return Response(
                    {'error': 'Game is already finished'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check if user is a player
            if user_id not in [str(game.x_player), str(game.o_player)]:
                return Response(
                    {'error': 'Not a player in this game'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # Determine current turn
            moves_played = len([cell for cell in game.board if cell])
            current_turn = "X" if moves_played % 2 == 0 else "O"

            # Check if it's player's turn
            if (user_id == str(game.x_player) and current_turn != "X") or \
               (user_id == str(game.o_player) and current_turn != "O"):
                return Response(
                    {'error': 'Not your turn'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check if cell is empty
            if game.board[index] != "":
                return Response(
                    {'error': 'Cell already occupied'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Make the move
            symbol = "X" if user_id == str(game.x_player) else "O"
            game.board[index] = symbol

            # Check for winner
            winner = self._check_winner(game.board)
            if winner:
                game.finished = True
                game.winner = winner
            elif all(cell != "" for cell in game.board):
                game.finished = True
                game.winner = "Draw"

            game.save()
            
            # Calculate next turn
            moves_played = len([cell for cell in game.board if cell])
            next_turn = "X" if moves_played % 2 == 0 else "O"
            
            # Broadcast game update
            broadcast_game_updated(game.room.code, game, next_turn if not game.finished else None)

            return Response(
                {'message': 'Move made successfully', 'game': GameSerializer(game).data},
                status=status.HTTP_200_OK
            )
        except Game.DoesNotExist:
            return Response(
                {'error': 'Game not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    def _check_winner(self, board):
        """Check if there's a winner on the board."""
        winning_combos = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # columns
            [0, 4, 8], [2, 4, 6]              # diagonals
        ]
        
        for combo in winning_combos:
            a, b, c = combo
            if board[a] and board[a] == board[b] == board[c]:
                return board[a]
        return None


class GameHistoryView(APIView):
    """
    Get game history for a room.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, code):
        try:
            room = Room.objects.get(code=code)
            user_id = str(request.user.id)

            # Check if user is in the room
            if user_id not in room.players:
                return Response(
                    {'error': 'Not a member of this room'},
                    status=status.HTTP_403_FORBIDDEN
                )

            finished_games = room.games.filter(finished=True).order_by('-created_at')
            serializer = GameSerializer(finished_games, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class GameActiveView(APIView):
    """
    Get active game in a room.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, code):
        try:
            room = Room.objects.get(code=code)
            user_id = str(request.user.id)

            # Check if user is in the room
            if user_id not in room.players:
                return Response(
                    {'error': 'Not a member of this room'},
                    status=status.HTTP_403_FORBIDDEN
                )

            active_game = room.games.filter(finished=False).first()
            if not active_game:
                return Response(
                    {'message': 'No active game'},
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = GameSerializer(active_game)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Room.DoesNotExist:
            return Response(
                {'error': 'Room not found'},
                status=status.HTTP_404_NOT_FOUND
            )
