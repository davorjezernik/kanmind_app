from django.db.models import Q
from rest_framework import generics
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from user_board.api.permissions import IsBoardOwnerOrMember
from user_board.api.serializers import (
    BoardSerializer, BoardDetailSerializer, BoardUpdateSerializer,
)
from user_board.models import Board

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