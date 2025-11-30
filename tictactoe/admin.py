"""
Admin configuration for TicTacToe application.
"""
from django.contrib import admin
from .models import Room, Game


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    """Admin interface for Room model."""
    list_display = ('code', 'host_id', 'player_count', 'created_at', 'last_activity')
    list_filter = ('created_at', 'last_activity')
    search_fields = ('code', 'host_id', 'players')
    readonly_fields = ('code', 'created_at', 'last_activity')
    ordering = ('-last_activity',)
    
    def player_count(self, obj):
        """Return the number of players in the room."""
        return len(obj.players) if obj.players else 0
    player_count.short_description = 'Players'


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    """Admin interface for Game model."""
    list_display = ('id', 'room_code', 'x_player', 'o_player', 'finished', 'winner', 'created_at')
    list_filter = ('finished', 'created_at')
    search_fields = ('room__code', 'x_player', 'o_player')
    readonly_fields = ('created_at', 'board_display')
    ordering = ('-created_at',)
    
    def room_code(self, obj):
        """Return the room code."""
        return obj.room.code
    room_code.short_description = 'Room Code'
    
    def board_display(self, obj):
        """Display the game board in a readable format."""
        if not obj.board or len(obj.board) != 9:
            return "Invalid board"
        
        board = obj.board
        display = f"""
        {board[0] or '-'} | {board[1] or '-'} | {board[2] or '-'}
        ---------
        {board[3] or '-'} | {board[4] or '-'} | {board[5] or '-'}
        ---------
        {board[6] or '-'} | {board[7] or '-'} | {board[8] or '-'}
        """
        return display
    board_display.short_description = 'Board'
