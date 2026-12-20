"""
URL routes for authentication.
Included under /api/ in kanmind_backend/urls.py.

registration/ - POST: create a new account
login/ - POST: log in with email and password
"""

from django.urls import path
from .views import RegistrationView, CustomLoginView
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('registration/', RegistrationView.as_view(), name='registration'),
    path('login/', CustomLoginView.as_view(), name='login')
]
