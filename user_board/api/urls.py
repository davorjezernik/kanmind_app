from django.urls import path
from user_board.api.views import BoardCreateView, BoardDetailView, EmailCheckView

urlpatterns = [
    path("boards/", BoardCreateView.as_view(), name="board-create"),
    path("boards/<int:pk>/", BoardDetailView.as_view(), name="board-detail"),
     path("email-check/", EmailCheckView.as_view(), name="email-check"),
]