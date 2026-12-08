from django.urls import path

from user_board.api.views import BoardCreateView, BoardDetailView

urlpatterns = [
    path("boards/", BoardCreateView.as_view(), name="board-create"),
    path("boards/<int:pk>/", BoardDetailView.as_view(), name="board-detail"),
]