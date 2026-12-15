from rest_framework import serializers
from user_task.models import Task
from django.contrib.auth.models import User
from user_auth_app.api.serializers import UserMiniSerializer

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["board", "title", "description", "status", "priority",
                  "assignee_id", "reviewer_id", "due_date"]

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
        return 0  # TODO: obj.comments.count() once Comment exists

class TaskUpdateSerializer(serializers.ModelSerializer):
    assignee_id = serializers.PrimaryKeyRelatedField(source="assignee", queryset=User.objects.all(), required=False, allow_null=True)
    reviewer_id = serializers.PrimaryKeyRelatedField(source="reviewer", queryset=User.objects.all(), required=False, allow_null=True)
    class Meta:
            model = Task
            fields = ["board", "title", "description", "status", "priority", 
                      "assignee_id", "reviewer_id", "due_date"]