"""Serializers for user registration and email-based login."""

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import serializers

from user_auth_app.models import UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    """Serializes a UserProfile (only the linked user id)."""
    class Meta:
        model = UserProfile
        fields = ['user']

class RegistrationSerializer(serializers.ModelSerializer):
    """
    Validates registration data and creates a new User.
    Expected input: fullname, email, password, repeated_password.
    The full name is stored in User.first_name, and the email is also
    used as the username, because Django needs a unique one and we log in by
    email. The password is never sent back in a response. The email is
    required here, although Django's User allows an empty one.
    """
    """Extra fields that don't exist on the User model; only used as input"""
    fullname = serializers.CharField(write_only=True)
    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['fullname', 'email', 'password', 'repeated_password']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True}
        }

    def validate_email(self, value):
        """Reject the email if another user already has it."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Email already exists')
        return value

    def validate(self, data):
        """Check that password and repeated_password are the same."""
        if data['password'] != data['repeated_password']:
            raise serializers.ValidationError({'error': 'passwords dont match'})
        return data

    def save(self):
        """Create the user with a hashed password and return it."""
        account = User(
            email=self.validated_data['email'],
            username=self.validated_data['email'],
            first_name=self.validated_data['fullname'],
        )
        """set_password() hashes the password, so it is never stored as plain text"""
        account.set_password(self.validated_data['password'])
        account.save()
        return account

class EmailLoginSerializer(serializers.Serializer):
    """
    Checks the login data (email + password).
    If the data is correct, the matching user is added to
    validated_data['user'] so the view can create a token for them.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        """Authenticate the user; raise an error if email or password is wrong."""
        """authenticate() checks against the username field, which we set to the email at registration"""
        user = authenticate(username=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError({'error': 'Invalid email or password'})
        data['user'] = user
        return data

class UserMiniSerializer(serializers.ModelSerializer):
    """Short user representation (id, email, fullname) for nesting in boards and tasks."""
    fullname = serializers.CharField(source="first_name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "fullname"]
