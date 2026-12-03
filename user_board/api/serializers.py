from rest_framework import serializers
from user_board.models import Board


class BoardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Board
        fields = ["id", "title", "members", "owner"]
        read_only_fields = ["owner"]