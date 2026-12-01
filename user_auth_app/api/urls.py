"""URL routes for authentication. Included under /api/ in kanmind_backend/urls.py."""

from django.urls import path
from .views import RegistrationView, CustomLoginView
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    # POST /api/registration/ - create a new account
    path('registration/', RegistrationView.as_view(), name='registration'),
    # POST /api/login/ - log in with email and password
    path('login/', CustomLoginView.as_view(), name='login')
]
