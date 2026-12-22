"""API views for tasks and comments."""

from django.db.models import Q
from rest_framework import generics
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from user_task.api.serializers import TaskSerializer, TaskDetailSerializer, TaskUpdateSerializer, CommentSerializer
from user_task.models import Task, Comment
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from user_board.models import Board
from user_board.api.permissions import is_board_member

class TaskCreateView(generics.ListCreateAPIView):
    """GET: list tasks from the user's boards. POST: create a task (board members only)."""
    serializer_class = TaskSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return tasks from all boards the user owns or is a member of."""
        user = self.request.user
        """distinct() avoids duplicates when a board matches through several members"""
        return Task.objects.filter(Q(board__owner=user) | Q(board__members=user)).distinct()

    def create(self, request, *args, **kwargs):
        """Create the task and return it with nested assignee and reviewer info."""
        """Check the board first, so a missing board gives 404 and a foreign board 403"""
        board = self.get_board(request.data.get("board"))
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)               
        task = serializer.save(created_by=request.user)
        return Response(TaskDetailSerializer(task).data, status=status.HTTP_201_CREATED)

    def get_board(self, board_id):
        """Return the board, or raise 400 (bad id), 404 (not found) or 403 (not a member)."""
        if not str(board_id).isdigit():
            raise ValidationError({"board": "A valid board id is required."})
        board = get_object_or_404(Board, pk=board_id)
        if not is_board_member(board, self.request.user):
            raise PermissionDenied("You must be a member of this board.")
        return board

class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Endpoint for a single task."""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]

    queryset = Task.objects.all()

    def get_serializer_class(self):
            """Use the update serializer for PATCH, the detail serializer otherwise."""
            if self.request.method == "PATCH":
                return TaskUpdateSerializer
            return TaskDetailSerializer

    def get_object(self):
        """Return the task, or raise 404 (not found) or 403 (no access)."""
        task = get_object_or_404(Task, pk=self.kwargs["pk"])
        user = self.request.user

        """DELETE: only the task creator or the board owner"""
        if self.request.method == "DELETE":
            if user != task.created_by and user != task.board.owner:
                raise PermissionDenied("Only the creator or the board owner can delete this task.")
        elif not is_board_member(task.board, user):
            """GET / PATCH: any board member"""
            raise PermissionDenied("You must be a member of this board.")
        return task

class AssignedToMeView(generics.ListAPIView):
    """Tasks where the logged-in user is the assignee."""
    serializer_class = TaskDetailSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return the tasks assigned to the logged-in user."""
        return Task.objects.filter(assignee=self.request.user)

class ReviewingView(generics.ListAPIView):
    """Tasks where the logged-in user is the reviewer."""
    serializer_class = TaskDetailSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return the tasks the logged-in user reviews."""
        return Task.objects.filter(reviewer=self.request.user)

class TaskFromUrlMixin:
    """Shared helper for views whose URL contains a task_id."""
    def get_task(self):
        """Return the task from the URL, or raise 404 (not found) or 403 (not a member)."""
        task = get_object_or_404(Task, pk=self.kwargs["task_id"])
        if not is_board_member(task.board, self.request.user):
            raise PermissionDenied("You must be a member of this board.")
        return task

class CommentView(TaskFromUrlMixin, generics.ListCreateAPIView):
    """GET: list the comments of a task. POST: add a comment (board members only)."""

    serializer_class = CommentSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return all comments of the task."""
        return self.get_task().comments.all()

    def create(self, request, *args, **kwargs):
        """Check the task and board access before the comment is validated."""
        self.task = self.get_task()
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        """Save the comment with the task from the URL and the logged-in user as author."""
        serializer.save(task=self.task, author=self.request.user)

class CommentDetailView(TaskFromUrlMixin, generics.DestroyAPIView):
    """DELETE: remove a comment (author only)."""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    http_method_names = ["delete"]

    def get_object(self):
        """Return the comment, or raise 404 (not found) or 403 (not the author)."""
        task = self.get_task()
        comment = get_object_or_404(Comment, pk=self.kwargs["comment_id"], task=task)
        if comment.author != self.request.user:
            raise PermissionDenied("Only the author can delete this comment.")
        return comment
