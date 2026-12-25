"""Serializers for tasks and comments."""

from django.contrib.auth.models import User
from rest_framework import serializers

from user_auth_app.api.serializers import UserMiniSerializer
from user_board.api.permissions import is_board_member
from user_task.models import Comment, Task


class TaskSerializer(serializers.ModelSerializer):
    """Task create and list: assignee and reviewer are given as user IDs."""
    assignee_id = serializers.PrimaryKeyRelatedField(
        source="assignee", queryset=User.objects.all(),
        required=False, allow_null=True)
    reviewer_id = serializers.PrimaryKeyRelatedField(
        source="reviewer", queryset=User.objects.all(),
        required=False, allow_null=True)

    class Meta:
        model = Task
        fields = ["id", "board", "title", "description", "status", "priority",
                  "assignee_id", "reviewer_id", "due_date"]

    def validate(self, data):
        """Assignee and reviewer (if given) must be members of the board."""
        board = data["board"]
        for field in ("assignee", "reviewer"):
            user = data.get(field)
            if user and not is_board_member(board, user):
                raise serializers.ValidationError(
                    {f"{field}_id": "User must be a member of the board."})
        return data


class TaskDetailSerializer(serializers.ModelSerializer):
    """
    Task output with nested assignee and reviewer info and the comment count.
    """
    assignee = UserMiniSerializer(read_only=True)
    reviewer = UserMiniSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ["id", "board", "title", "description", "status", "priority",
                  "assignee", "reviewer", "due_date", "comments_count"]

    def get_comments_count(self, obj):
        """Number of comments on the task."""
        return obj.comments.count()


class TaskUpdateSerializer(serializers.ModelSerializer):
    """Task update (PATCH): assignee and reviewer are given as user IDs."""
    assignee_id = serializers.PrimaryKeyRelatedField(
        source="assignee", queryset=User.objects.all(),
        required=False, allow_null=True)
    reviewer_id = serializers.PrimaryKeyRelatedField(
        source="reviewer", queryset=User.objects.all(),
        required=False, allow_null=True)

    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority",
                  "assignee_id", "reviewer_id", "due_date"]

    def validate(self, data):
        """
        The board can't be changed; assignee and reviewer must be board
        members.
        """
        board_id = self.initial_data.get("board", self.instance.board_id)
        if str(board_id) != str(self.instance.board_id):
            raise serializers.ValidationError(
                {"board": "The board of a task can't be changed."})
        board = self.instance.board
        for field in ("assignee", "reviewer"):
            user = data.get(field)
            if user and not is_board_member(board, user):
                raise serializers.ValidationError(
                    {f"{field}_id": "User must be a member of the board."})
        return data

    def to_representation(self, instance):
        """
        Return the task like the spec: nested users, no board and no
        comments_count.
        """
        data = TaskDetailSerializer(instance).data
        data.pop("board")
        data.pop("comments_count")
        return data


class CommentSerializer(serializers.ModelSerializer):
    """Comment input and output; only the content can be set by the client."""
    """Full name of the author (stored in User.first_name)."""
    author = serializers.CharField(source="author.first_name", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "created_at", "author", "content"]
