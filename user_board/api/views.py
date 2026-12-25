"""API views for boards and the email check."""

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.authentication import (
    SessionAuthentication, TokenAuthentication,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from user_auth_app.api.serializers import UserMiniSerializer
from user_board.api.permissions import IsBoardOwnerOrMember
from user_board.api.serializers import (
    BoardDetailSerializer, BoardSerializer, BoardUpdateSerializer,
)
from user_board.models import Board


class BoardCreateView(generics.ListCreateAPIView):
    """GET: list the user's boards. POST: create a new board."""
    serializer_class = BoardSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only boards the user owns or is a member of."""
        user = self.request.user
        """
        distinct() avoids duplicates when a board matches through several
        members
        """
        return Board.objects.filter(Q(owner=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        """Save the board with the logged-in user as owner."""
        serializer.save(owner=self.request.user)


class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET: board details. PATCH: update title/members. DELETE: owner only."""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, IsBoardOwnerOrMember]
    """
    All boards: a missing board gives 404, a foreign board gives 403
    (access is checked by IsBoardOwnerOrMember).
    """
    queryset = Board.objects.all()
    """PUT is not supported; only partial updates via PATCH."""
    http_method_names = ["get", "patch", "delete"]

    def get_serializer_class(self):
        """
        Use a separate serializer for PATCH, which has its own input/output
        format.
        """
        if self.request.method == "PATCH":
            return BoardUpdateSerializer
        return BoardDetailSerializer


class EmailCheckView(APIView):
    """GET ?email=...: return the user with this email, if one exists."""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Validate the email parameter and return the matching user."""
        """400: no email given"""
        email = request.query_params.get("email")
        if not email:
            return Response({"detail": "Email parameter is required."},
                            status=status.HTTP_400_BAD_REQUEST)

        """400: not a valid email address"""
        try:
            validate_email(email)
        except ValidationError:
            return Response({"detail": "Invalid email format."},
                            status=status.HTTP_400_BAD_REQUEST)

        """404: no user with this email (case-insensitive match)"""
        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            return Response({"detail": "Email not found."},
                            status=status.HTTP_404_NOT_FOUND)

        """200: basic user info"""
        return Response(UserMiniSerializer(user).data)
