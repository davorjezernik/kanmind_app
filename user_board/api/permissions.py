"""Permission class and helper for board access."""

from rest_framework.permissions import BasePermission


class IsBoardOwnerOrMember(BasePermission):
    """Owner or member may view/edit; only the owner may delete."""

    def has_object_permission(self, request, view, obj):
        """
        Check whether the user may access this board with the given method.
        """
        is_owner = obj.owner == request.user
        """Deleting a board is reserved for its owner."""
        if request.method == "DELETE":
            return is_owner
        """GET / PATCH: the owner or any board member is allowed."""
        return is_owner or obj.members.filter(pk=request.user.pk).exists()


def is_board_member(board, user):
    """True if the user is the board's owner or one of its members."""
    return (
        board.owner_id == user.id
        or board.members.filter(pk=user.pk).exists()
    )
