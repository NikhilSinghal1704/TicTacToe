"""
Utility functions for broadcasting WebSocket events from REST API views.
"""
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


def broadcast_game_started(room_code, game):
    """
    Broadcast game started event to all clients in the room.
    
    Args:
        room_code: Room code
        game: Game instance
    """
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"room_{room_code}",
        {
            "type": "game_started",
            "game_id": game.id,
            "x_player": str(game.x_player),
            "o_player": str(game.o_player),
            "board": game.board
        }
    )


def broadcast_game_updated(room_code, game, current_turn=None):
    """
    Broadcast game update event to all clients in the room.
    
    Args:
        room_code: Room code
        game: Game instance
        current_turn: Current player's turn ('X' or 'O')
    """
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"room_{room_code}",
        {
            "type": "game_updated",
            "game_id": game.id,
            "board": game.board,
            "finished": game.finished,
            "winner": game.winner,
            "current_turn": current_turn
        }
    )


def broadcast_room_updated(room_code, room):
    """
    Broadcast room update event to all clients in the room.
    
    Args:
        room_code: Room code
        room: Room instance
    """
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"room_{room_code}",
        {
            "type": "room_updated",
            "players": room.players,
            "host_id": str(room.host_id)
        }
    )
