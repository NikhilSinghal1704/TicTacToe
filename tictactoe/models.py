"""
Models for TicTacToe application.
"""
from django.db import models
from django.utils import timezone
from nanoid import generate
import random


def generate_numeric_code():
    """Generate a unique 6-digit numeric code for rooms."""
    return generate("0123456789", 6)


class Room(models.Model):
    """
    Represents a game room where players can join and play TicTacToe.
    
    A room can have up to 2 players. The first player to join becomes the host.
    """
    code = models.CharField(
        max_length=6,
        unique=True,
        default=generate_numeric_code,
        editable=False,
        help_text="Unique 6-digit room code"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the room was created"
    )
    players = models.JSONField(
        default=list,
        help_text="List of player IDs in the room (max 2)"
    )
    host_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="ID of the room host (first player to join)"
    )
    last_activity = models.DateTimeField(
        default=timezone.now,
        help_text="Timestamp of last activity in the room"
    )
    
    class Meta:
        ordering = ['-last_activity']
        verbose_name = "Room"
        verbose_name_plural = "Rooms"
    
    def __str__(self):
        return f"Room {self.code} ({len(self.players)}/2 players)"
    
    def touch(self):
        """Update last_activity to current time."""
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])
    
    def add_player(self, player_id: str) -> bool:
        """
        Add a player to the room.
        
        Args:
            player_id: Unique identifier for the player
            
        Returns:
            True if player was added successfully, False if room is full
        """
        if player_id in self.players:
            return True  # Player already in room
        
        if len(self.players) < 2:
            self.players.append(player_id)
            self.save()
            return True
        
        return False  # Room is full
    
    def remove_player(self, player_id: str):
        """
        Remove a player from the room.
        
        Args:
            player_id: Unique identifier for the player
        """
        if player_id in self.players:
            self.players.remove(player_id)
            
            # Transfer host to remaining player if host leaves
            if player_id == self.host_id:
                self.host_id = self.players[0] if self.players else None
            
            self.save()
    
    def has_space(self) -> bool:
        """Check if the room has space for more players."""
        return len(self.players) < 2


class Game(models.Model):
    """
    Represents a single TicTacToe game within a room.
    
    Each game has two players (X and O) and a 9-cell board.
    """
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='games',
        help_text="Room where the game is being played"
    )
    x_player = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Player ID assigned to X"
    )
    o_player = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Player ID assigned to O"
    )
    board = models.JSONField(
        default=list,
        help_text="9-element array representing the game board"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the game was created"
    )
    finished = models.BooleanField(
        default=False,
        help_text="Whether the game has finished"
    )
    winner = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        help_text="Winner of the game: 'X', 'O', or 'Draw'"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Game"
        verbose_name_plural = "Games"
    
    def __str__(self):
        status = "Finished" if self.finished else "In Progress"
        return f"Game in Room {self.room.code} - {status}"
    
    def save(self, *args, **kwargs):
        """Ensure board always has 9 cells."""
        if not self.board or len(self.board) != 9:
            self.board = [""] * 9
        super().save(*args, **kwargs)
    
    @classmethod
    def create_game(cls, room, player_ids: list):
        """
        Factory method to create a new game with random player assignment.
        
        Args:
            room: Room instance where the game will be played
            player_ids: List of exactly 2 player IDs
            
        Returns:
            New Game instance
            
        Raises:
            ValueError: If player_ids doesn't contain exactly 2 players
        """
        if len(player_ids) != 2:
            raise ValueError("Exactly 2 players required to start a game")
        
        # Randomly assign X and O
        x_player, o_player = random.sample(player_ids, 2)
        
        return cls.objects.create(
            room=room,
            x_player=x_player,
            o_player=o_player,
            board=[""] * 9
        )
