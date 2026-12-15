from django.db.models import Q
from rest_framework import generics
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from user_task.api.serializers import TaskSerializer, TaskDetailSerializer, TaskUpdateSerializer
from user_task.models import Task

class TaskCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
            user = self.request.user
            return Task.objects.filter(Q(board__owner=user) | Q(board__members=user)).distinct()

class TaskDetailView(generics.ListAPIView ):
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    http_method_names = ["get", "patch", "delete"]

    queryset = Task.objects.all()

    def get_serializer_class(self):
            if self.request.method == "PATCH":
                return TaskUpdateSerializer
            return TaskDetailSerializer

class AssignedToMeView(generics.ListAPIView):
    """Tasks where the logged-in user is the assignee."""
    serializer_class = TaskDetailSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(assignee=self.request.user)


class ReviewingView(generics.ListAPIView):
    """Tasks where the logged-in user is the reviewer."""
    serializer_class = TaskDetailSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(reviewer=self.request.user)