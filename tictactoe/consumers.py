"""
WebSocket consumer for TicTacToe real-time updates.
Handles only WebSocket communication - all business logic is in REST API views.
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Room, Game


class TicTacToeConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time game updates.
    Only handles broadcasting events - business logic is in REST API.
    """

    async def connect(self):
        """Handle WebSocket connection."""
        self.room_code = self.scope["url_route"]["kwargs"]["room_code"]
        self.room_group_name = f"room_{self.room_code}"

        # Get user from scope (Django auth middleware)
        self.user = self.scope.get("user")
        
        # Check if user is authenticated
        if not self.user or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        # Verify room exists
        room = await self.get_room(self.room_code)
        if not room:
            await self.accept()
            await self.send(json.dumps({
                "type": "error",
                "message": "Room does not exist"
            }))
            await self.close(code=4004)
            return

        # Verify user is in the room
        user_id = str(self.user.id)
        if user_id not in room.players:
            await self.accept()
            await self.send(json.dumps({
                "type": "error",
                "message": "You are not a member of this room"
            }))
            await self.close(code=4003)
            return

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        # Update room activity
        await self.touch_room(room)

        # Send initial room state
        await self.send(json.dumps({
            "type": "connected",
            "message": "Connected to room",
            "room_code": self.room_code,
            "user_id": user_id
        }))

        # Notify others that user joined
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "user_joined",
                "user_id": user_id,
                "players": room.players
            }
        )

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        if hasattr(self, 'room_group_name'):
            # Notify others that user disconnected
            if hasattr(self, 'user') and self.user.is_authenticated:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "user_left",
                        "user_id": str(self.user.id)
                    }
                )

            # Leave room group
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """
        Handle incoming WebSocket messages.
        This only handles heartbeat and ping - all game logic is via REST API.
        """
        try:
            data = json.loads(text_data)
            message_type = data.get("type")

            # Update room activity on any message
            room = await self.get_room(self.room_code)
            if room:
                await self.touch_room(room)

            if message_type == "ping":
                # Respond to ping for connection keepalive
                await self.send(json.dumps({
                    "type": "pong",
                    "timestamp": data.get("timestamp")
                }))

            elif message_type == "get_state":
                # Send current game state
                await self.send_current_state()

            else:
                # Unknown message type
                await self.send(json.dumps({
                    "type": "error",
                    "message": f"Unknown message type: {message_type}"
                }))

        except json.JSONDecodeError:
            await self.send(json.dumps({
                "type": "error",
                "message": "Invalid JSON"
            }))
        except Exception as e:
            await self.send(json.dumps({
                "type": "error",
                "message": str(e)
            }))

    # ======================
    # Event Handlers (from group_send)
    # ======================

    async def user_joined(self, event):
        """Broadcast when a user joins the room."""
        await self.send(json.dumps({
            "type": "user_joined",
            "user_id": event["user_id"],
            "players": event["players"]
        }))

    async def user_left(self, event):
        """Broadcast when a user leaves the room."""
        await self.send(json.dumps({
            "type": "user_left",
            "user_id": event["user_id"]
        }))

    async def game_started(self, event):
        """Broadcast when a game starts."""
        await self.send(json.dumps({
            "type": "game_started",
            "game_id": event["game_id"],
            "x_player": event["x_player"],
            "o_player": event["o_player"],
            "board": event["board"]
        }))

    async def game_updated(self, event):
        """Broadcast when a game is updated (move made)."""
        await self.send(json.dumps({
            "type": "game_updated",
            "game_id": event["game_id"],
            "board": event["board"],
            "finished": event["finished"],
            "winner": event.get("winner"),
            "current_turn": event.get("current_turn")
        }))

    async def room_updated(self, event):
        """Broadcast when room is updated."""
        await self.send(json.dumps({
            "type": "room_updated",
            "players": event["players"],
            "host_id": event["host_id"]
        }))

    # ======================
    # Helper Methods
    # ======================

    async def send_current_state(self):
        """Send current room and game state."""
        room = await self.get_room(self.room_code)
        if not room:
            await self.send(json.dumps({
                "type": "error",
                "message": "Room not found"
            }))
            return

        active_game = await self.get_active_game(self.room_code)
        
        state = {
            "type": "current_state",
            "room": {
                "code": room.code,
                "players": room.players,
                "host_id": room.host_id
            },
            "game": None
        }

        if active_game:
            moves_played = len([cell for cell in active_game.board if cell])
            state["game"] = {
                "id": active_game.id,
                "x_player": active_game.x_player,
                "o_player": active_game.o_player,
                "board": active_game.board,
                "finished": active_game.finished,
                "winner": active_game.winner,
                "current_turn": "X" if moves_played % 2 == 0 else "O"
            }

        await self.send(json.dumps(state))

    # ======================
    # Database Operations
    # ======================

    @database_sync_to_async
    def get_room(self, code):
        """Get room by code."""
        try:
            return Room.objects.get(code=code)
        except Room.DoesNotExist:
            return None

    @database_sync_to_async
    def touch_room(self, room):
        """Update room's last activity."""
        room.touch()

    @database_sync_to_async
    def get_active_game(self, room_code):
        """Get active game in room."""
        try:
            room = Room.objects.get(code=room_code)
            return room.games.filter(finished=False).first()
        except Room.DoesNotExist:
            return None

