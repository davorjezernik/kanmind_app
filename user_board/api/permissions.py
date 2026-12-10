from rest_framework.permissions import BasePermission

class IsBoardOwnerOrMember(BasePermission):
    """Owner or member may view/edit; only the owner may delete."""

    def has_object_permission(self, request, view, obj):
        is_owner = obj.owner == request.user
        if request.method == "DELETE":
            return is_owner
        return is_owner or obj.members.filter(pk=request.user.pk).exists()