from django.db.models import Q
from rest_framework import generics
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from user_board.api.permissions import IsBoardOwnerOrMember
from user_board.api.serializers import (
    BoardSerializer, BoardDetailSerializer, BoardUpdateSerializer,
)
from user_board.models import Board
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from user_auth_app.api.serializers import UserMiniSerializer

class BoardCreateView(generics.ListCreateAPIView):
    serializer_class = BoardSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only boards the user owns or is a member of
        user = self.request.user
        return Board.objects.filter(Q(owner=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        # The logged-in user becomes the owner
        serializer.save(owner=self.request.user)

class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, IsBoardOwnerOrMember]
    queryset = Board.objects.all()          
    http_method_names = ["get", "patch", "delete"]  

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return BoardUpdateSerializer
        return BoardDetailSerializer

class EmailCheckView(APIView):
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]                 # -> 401

    def get(self, request):
        email = request.query_params.get("email")
        if not email:
            return Response({"detail": "Email parameter is required."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_email(email)
        except ValidationError:
            return Response({"detail": "Invalid email format."},
                            status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            return Response({"detail": "Email not found."},
                            status=status.HTTP_404_NOT_FOUND)

        return Response(UserMiniSerializer(user).data)