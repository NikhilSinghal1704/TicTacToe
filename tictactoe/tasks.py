"""
Celery tasks for TicTacToe application.
"""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task
def cleanup_inactive_rooms():
    """
    Remove rooms that have been inactive for more than 1 hour.
    This task should be scheduled to run periodically.
    """
    from .models import Room
    
    threshold = timezone.now() - timedelta(hours=1)
    inactive_rooms = Room.objects.filter(last_activity__lt=threshold)
    count = inactive_rooms.count()
    
    if count > 0:
        logger.info(f"Deleting {count} inactive rooms")
        inactive_rooms.delete()
        return f"Deleted {count} inactive rooms"
    
    logger.info("No inactive rooms to delete")
    return "No inactive rooms to delete"


@shared_task
def cleanup_old_finished_games():
    """
    Remove finished games older than 7 days.
    This task should be scheduled to run periodically.
    """
    from .models import Game
    
    threshold = timezone.now() - timedelta(days=7)
    old_games = Game.objects.filter(finished=True, created_at__lt=threshold)
    count = old_games.count()
    
    if count > 0:
        logger.info(f"Deleting {count} old finished games")
        old_games.delete()
        return f"Deleted {count} old finished games"
    
    logger.info("No old finished games to delete")
    return "No old finished games to delete"


@shared_task
def send_game_reminder(user_id, room_code):
    """
    Send a reminder to a user about an active game.
    This is a placeholder for future notification functionality.
    
    Args:
        user_id: User ID
        room_code: Room code
    """
    logger.info(f"Reminder sent to user {user_id} for room {room_code}")
    return f"Reminder sent to user {user_id}"
