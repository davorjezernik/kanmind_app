from rest_framework import serializers
from user_auth_app.api.serializers import UserMiniSerializer
from user_board.models import Board


class BoardSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()
    ticket_count = serializers.SerializerMethodField()
    tasks_to_do_count = serializers.SerializerMethodField()
    tasks_high_prio_count = serializers.SerializerMethodField()

    class Meta:
        model = Board
        fields = ["id", "title", "members", "member_count", "ticket_count",
                  "tasks_to_do_count", "tasks_high_prio_count", "owner_id"]
        extra_kwargs = {"members": {"write_only": True}}

    def get_member_count(self, obj):
        return obj.members.count()

    def get_ticket_count(self, obj):
        return 0  # TODO: obj.tasks.count() once Task exists

    def get_tasks_to_do_count(self, obj):
        return 0  # TODO: obj.tasks.filter(status="to-do").count()

    def get_tasks_high_prio_count(self, obj):
        return 0  # TODO: obj.tasks.filter(priority="high").count()

class BoardDetailSerializer(serializers.ModelSerializer):
    """Single board with nested members (and tasks, once the Task model exists)."""

    owner_id = serializers.IntegerField(read_only=True)
    members = UserMiniSerializer(many=True, read_only=True)
    # tasks = TaskSerializer(many=True, read_only=True)  # later

    class Meta:
        model = Board
        fields = ["id", "title", "owner_id", "members"]