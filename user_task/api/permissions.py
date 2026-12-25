"""Permission classes for tasks and comments."""

from rest_framework.permissions import BasePermission

from user_board.api.permissions import is_board_member


class IsTaskBoardMember(BasePermission):
    """
    Board members may view/edit a task; only its creator or the board owner may
    delete it.
    """
    message = "You must be a member of this board."

    def has_object_permission(self, request, view, obj):
        """
        Check whether the user may access this task with the given method.
        """
        user = request.user
        if request.method == "DELETE":
            """
            Deleting a task is reserved for its creator and the board owner.
            """
            self.message = (
                "Only the creator or the board owner can delete this task."
            )
            return user == obj.created_by or user == obj.board.owner
        """GET / PATCH: the owner or any board member is allowed."""
        return is_board_member(obj.board, user)


class IsCommentAuthor(BasePermission):
    """Only the author of a comment may delete it."""
    message = "Only the author can delete this comment."

    def has_object_permission(self, request, view, obj):
        """True if the logged-in user wrote the comment."""
        return obj.author == request.user
