"""Database model for Kanban boards."""

from django.contrib.auth.models import User
from django.db import models


class Board(models.Model):
    """
    A Kanban board owned by one user and shared with any number of members.
    """
    title = models.CharField(max_length=255)
    """Deleting the owner also deletes all of their boards."""
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="owned_boards"
    )
    """Users who can access the board besides the owner (may be empty)."""
    members = models.ManyToManyField(
        User, related_name="boards", blank=True
    )

    def __str__(self):
        """Show the title in the admin and the shell."""
        return self.title
