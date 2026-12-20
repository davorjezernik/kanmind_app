"""API views for user registration and login."""

from rest_framework import generics
from user_auth_app.models import UserProfile
from .serializers import UserProfileSerializer
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .serializers import RegistrationSerializer, EmailLoginSerializer
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework import status

class UserProfileList(generics.ListCreateAPIView):
    """List all user profiles or create a new one (not linked to a URL yet)."""
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer

class UserProfileDetail(generics.RetrieveUpdateDestroyAPIView):
    """Get, update or delete a single user profile (not linked to a URL yet)."""
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer

class RegistrationView(APIView):
    """
    POST /api/registration/
    Creates a new user and returns an auth token plus the user's data.
    Public endpoint: anyone can register without being logged in.
    Responses:
        201: token, fullname, email, user_id
        400: invalid data (e.g. email already exists, passwords don't match)
    """

    permission_classes = [AllowAny]

    def post(self, request):
        """Validate the data, create the user and return the token and user info."""
        serializer = RegistrationSerializer(data=request.data)

        data={}

        if serializer.is_valid():
            saved_account = serializer.save()
            """Create a token so the user is logged in right after registering"""
            token, created = Token.objects.get_or_create(user=saved_account)
            data={
                'token': token.key,
                'fullname': saved_account.first_name,
                'email': saved_account.email,
                'user_id': saved_account.id
            }
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response(data, status=status.HTTP_201_CREATED)

class CustomLoginView(APIView):
    """
    POST /api/login/
    Logs a user in with email and password and returns their auth token.
    Custom view because DRF's obtain_auth_token expects a username, not an email.
    Public endpoint: no token is needed to log in.
    Responses:
        200: token, fullname, email, user_id
        400: wrong email or password
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """Check the login data and return the token and user info."""
        serializer = EmailLoginSerializer(data=request.data)

        data={}

        if serializer.is_valid():
            """The serializer puts the authenticated user into validated_data"""
            user = serializer.validated_data['user']
            """Reuse the user's existing token, or create one on the first login"""
            token, created = Token.objects.get_or_create(user=user)
            data={
                'token': token.key,
                'fullname': user.first_name,
                'email': user.email,
                'user_id': user.id
            }
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response(data, status=status.HTTP_200_OK)
