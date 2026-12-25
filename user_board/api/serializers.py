"""Serializers for boards."""

from django.contrib.auth.models import User
from rest_framework import serializers

from user_auth_app.api.serializers import UserMiniSerializer
from user_board.models import Board
from user_task.api.serializers import TaskDetailSerializer


class BoardSerializer(serializers.ModelSerializer):
    """
    Board list/create: accepts title + member IDs, returns summary counts.
    """
    member_count = serializers.SerializerMethodField()
    ticket_count = serializers.SerializerMethodField()
    tasks_to_do_count = serializers.SerializerMethodField()
    tasks_high_prio_count = serializers.SerializerMethodField()

    class Meta:
        model = Board
        fields = ["id", "title", "members", "member_count", "ticket_count",
                  "tasks_to_do_count", "tasks_high_prio_count", "owner_id"]
        """
        Member IDs are only sent on create; responses show member_count
        instead.
        """
        extra_kwargs = {"members": {"write_only": True}}

    def get_member_count(self, obj):
        """Number of members on the board (owner not included)."""
        return obj.members.count()

    def get_ticket_count(self, obj):
        """Total number of tasks on the board."""
        return obj.tasks.count()

    def get_tasks_to_do_count(self, obj):
        """Number of tasks with status "to-do"."""
        return obj.tasks.filter(status="to-do").count()

    def get_tasks_high_prio_count(self, obj):
        """Number of tasks with priority "high"."""
        return obj.tasks.filter(priority="high").count()


class BoardTaskSerializer(TaskDetailSerializer):
    """
    Task inside a board detail: like TaskDetailSerializer, without the board
    id.
    """
    class Meta(TaskDetailSerializer.Meta):
        fields = ["id", "title", "description", "status", "priority",
                  "assignee", "reviewer", "due_date", "comments_count"]


class BoardDetailSerializer(serializers.ModelSerializer):
    """Single board with nested members and tasks."""
    owner_id = serializers.IntegerField(read_only=True)
    members = UserMiniSerializer(many=True, read_only=True)
    tasks = BoardTaskSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = ["id", "title", "owner_id", "members", "tasks"]


class BoardUpdateSerializer(serializers.ModelSerializer):
    """PATCH: accepts title + member IDs, returns owner_data + members_data."""
    """Input: list of user IDs that replaces the current member list."""
    members = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), many=True, write_only=True, required=False
    )
    """Output: full user info for the owner and the (updated) members."""
    owner_data = UserMiniSerializer(source="owner", read_only=True)
    members_data = UserMiniSerializer(
        source="members", many=True, read_only=True
    )

    class Meta:
        model = Board
        fields = ["id", "title", "members", "owner_data", "members_data"]
