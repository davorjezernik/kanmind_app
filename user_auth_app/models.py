from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """
    Extra profile data for a User (one profile per user).
    Currently only holds the link to the user; the full name is
    stored directly in User.first_name.
    """
    """Deleting the user also deletes their profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        """Show the username in the admin and the shell."""
        return self.user.username
