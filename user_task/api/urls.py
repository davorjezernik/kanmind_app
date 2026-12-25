"""
URL routes for tasks and comments.
Included under /api/ in core/urls.py.

tasks/ - GET: list tasks from the user's boards, POST: create a task
tasks/<pk>/ - single task
tasks/assigned-to-me/ - GET: tasks where the user is the assignee
tasks/reviewing/ - GET: tasks where the user is the reviewer
tasks/<task_id>/comments/ - GET: list the comments of a task,
    POST: add a comment
tasks/<task_id>/comments/<comment_id>/ - DELETE: remove a comment (author only)
"""

from django.urls import path

from user_task.api.views import (
    AssignedToMeView, CommentDetailView, CommentView,
    ReviewingView, TaskCreateView, TaskDetailView,
)

urlpatterns = [
    path("tasks/", TaskCreateView.as_view(), name="task-create"),
    path("tasks/<int:pk>/", TaskDetailView.as_view(), name="task-detail"),
    path("tasks/assigned-to-me/", AssignedToMeView.as_view(),
         name="task-assigned"),
    path("tasks/reviewing/", ReviewingView.as_view(), name="task-reviewing"),
    path("tasks/<int:task_id>/comments/", CommentView.as_view(),
         name="task-comments"),
    path("tasks/<int:task_id>/comments/<int:comment_id>/",
         CommentDetailView.as_view(), name="comment-detail"),
]
