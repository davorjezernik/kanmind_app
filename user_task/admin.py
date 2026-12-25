from django.contrib import admin

from user_task.models import Comment, Task

admin.site.register([Task, Comment])
