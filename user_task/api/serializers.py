from rest_framework import serializers
from user_task.models import Task, Comment
from django.contrib.auth.models import User
from user_auth_app.api.serializers import UserMiniSerializer
from user_board.api.permissions import is_board_member

class TaskSerializer(serializers.ModelSerializer):
    assignee_id = serializers.PrimaryKeyRelatedField(
        source="assignee", queryset=User.objects.all(), required=False, allow_null=True)
    reviewer_id = serializers.PrimaryKeyRelatedField(
        source="reviewer", queryset=User.objects.all(), required=False, allow_null=True)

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
    assignee_id = serializers.PrimaryKeyRelatedField(source="assignee", queryset=User.objects.all(), required=False, allow_null=True)
    reviewer_id = serializers.PrimaryKeyRelatedField(source="reviewer", queryset=User.objects.all(), required=False, allow_null=True)
    class Meta:
            model = Task
            fields = ["board", "title", "description", "status", "priority", 
                      "assignee_id", "reviewer_id", "due_date"]

class CommentSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.first_name", read_only=True)
    class Meta:
        model = Comment
        fields = ["id", "created_at", "author", "content"]