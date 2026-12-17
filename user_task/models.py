from django.db import models

# Create your models here.
from django.contrib.auth.models import User
from django.db import models


class Task(models.Model):
    title = models.CharField(max_length=255)
    description = models.CharField(max_length=255)
    board = models.ForeignKey("user_board.Board", on_delete=models.CASCADE, related_name="tasks")
    status = models.CharField(max_length=20, choices=[("to-do","To do"),("in-progress","In progress"),("review","Review"),("done","Done")], default="to-do")
    priority = models.CharField(max_length=10, choices=[("low","Low"),("medium","Medium"),("high","High")], default="medium")
    assignee = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_tasks")
    reviewer = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewing_tasks")
    due_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title

class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author} on {self.task}"