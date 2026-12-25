"""Database models for tasks and their comments."""

from django.contrib.auth.models import User
from django.db import models


class Task(models.Model):
    """A task on a board, optionally with an assignee and a reviewer."""
    title = models.CharField(max_length=255)
    description = models.CharField(max_length=255, blank=True)
    """Deleting the board also deletes all of its tasks."""
    board = models.ForeignKey(
        "user_board.Board", on_delete=models.CASCADE, related_name="tasks"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ("to-do", "To do"),
            ("in-progress", "In progress"),
            ("review", "Review"),
            ("done", "Done"),
        ],
        default="to-do",
    )
    priority = models.CharField(
        max_length=10,
        choices=[("low", "Low"), ("medium", "Medium"), ("high", "High")],
        default="medium",
    )
    """
    If the assignee or reviewer is deleted, the task stays and the field is set
    to null.
    """
    assignee = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="assigned_tasks",
    )
    reviewer = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="reviewing_tasks",
    )
    due_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name="created_tasks",
    )

    def __str__(self):
        """Show the title in the admin and the shell."""
        return self.title


class Comment(models.Model):
    """A comment written by a user on a task."""
    """Deleting the task or the author also deletes the comment."""
    task = models.ForeignKey(
        Task, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="comments"
    )
    content = models.TextField()
    """Set automatically when the comment is created."""
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Show the author and the task in the admin and the shell."""
        return f"Comment by {self.author} on {self.task}"
