from django.urls import path
from user_task.api.views import TaskCreateView, TaskDetailView, AssignedToMeView, ReviewingView, CommentView

urlpatterns = [
    path("tasks/", TaskCreateView.as_view(), name="task-create"),
    path("tasks/<int:pk>/", TaskDetailView.as_view(), name="task-detail"),
    path("tasks/assigned-to-me/", AssignedToMeView.as_view(), name="task-assigned"),
    path("tasks/reviewing/", ReviewingView.as_view(), name="task-reviewing"),
    path("tasks/<int:pk>/comments/", CommentView.as_view(), name="task-comments"),
]
