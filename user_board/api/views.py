from rest_framework import generics
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from user_board.api.serializers import BoardSerializer
from user_board.models import Board
from rest_framework.authentication import SessionAuthentication, TokenAuthentication


class BoardCreateView(generics.CreateAPIView):
    queryset = Board.objects.all()
    serializer_class = BoardSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # The logged-in user becomes the owner
        serializer.save(owner=self.request.user)