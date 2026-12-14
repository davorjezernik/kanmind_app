from django.urls import path
from user_board.api.views import BoardCreateView, BoardDetailView, EmailCheckView

urlpatterns = [
    # GET: list the user's boards / POST: create a board
    path("boards/", BoardCreateView.as_view(), name="board-create"),
    # GET: board details / PATCH: update / DELETE: remove (owner only)
    path("boards/<int:pk>/", BoardDetailView.as_view(), name="board-detail"),
    # GET ?email=...: look up a user by email (e.g. to add them as a member)
    path("email-check/", EmailCheckView.as_view(), name="email-check"),
]
