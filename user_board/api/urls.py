from django.urls import path

from user_board.api.views import BoardCreateView

urlpatterns = [
    path("boards/", BoardCreateView.as_view(), name="board-create"),
]