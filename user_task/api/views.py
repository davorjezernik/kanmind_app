from django.db.models import Q
from rest_framework import generics
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from user_task.api.serializers import TaskSerializer, TaskDetailSerializer, TaskUpdateSerializer, CommentSerializer
from user_task.models import Task
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from user_board.models import Board
from user_board.api.permissions import is_board_member

class TaskCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
            user = self.request.user
            return Task.objects.filter(Q(board__owner=user) | Q(board__members=user)).distinct()

    def create(self, request, *args, **kwargs):
        board = self.get_board(request.data.get("board"))      
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)               
        task = serializer.save()
        return Response(TaskDetailSerializer(task).data, status=status.HTTP_201_CREATED)

    def get_board(self, board_id):
        """Return the board, or raise 400 (bad id), 404 (not found) or 403 (not a member)."""
        if not str(board_id).isdigit():
            raise ValidationError({"board": "A valid board id is required."})
        board = get_object_or_404(Board, pk=board_id)
        if not is_board_member(board, self.request.user):
            raise PermissionDenied("You must be a member of this board.")
        return board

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

class CommentView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.get_task().comments.all()

    def create(self, request, *args, **kwargs):
        # Check 404/403 before validating the body, so a non-member gets 403 even with empty content.
        self.task = self.get_task()
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(task=self.task, author=self.request.user)

    def get_task(self):
        """Return the task from the URL, or raise 404 (not found) / 403 (not a member)."""
        task = get_object_or_404(Task, pk=self.kwargs["pk"])
        if not is_board_member(task.board, self.request.user):
            raise PermissionDenied("You must be a member of this board.")
        return task
