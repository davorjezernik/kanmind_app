"""
URL routes for boards and the email check.
Included under /api/ in core/urls.py.

boards/ - GET: list the user's boards, POST: create a board
boards/<pk>/ - GET: board details, PATCH: update, DELETE: remove (owner only)
email-check/?email=... - GET: look up a user by email
    (e.g. to add them as a member)
"""

from django.urls import path

from user_board.api.views import (
    BoardCreateView, BoardDetailView, EmailCheckView,
)

urlpatterns = [
    path("boards/", BoardCreateView.as_view(), name="board-create"),
    path("boards/<int:pk>/", BoardDetailView.as_view(), name="board-detail"),
    path("email-check/", EmailCheckView.as_view(), name="email-check"),
]
