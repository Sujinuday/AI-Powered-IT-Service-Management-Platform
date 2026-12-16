from rest_framework import permissions


class TicketRolePermission(permissions.BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)
        role = getattr(profile, "role", None)

        # Everyone with an approved role can view tickets
        if request.method in permissions.SAFE_METHODS:
            return role in ["EMPLOYEE", "ENGINEER", "ADMIN"]

        # Employees and admins can create tickets
        if request.method == "POST":
            return role in ["EMPLOYEE", "ADMIN"]

        # Only engineers and admins can update tickets
        if request.method in ["PUT", "PATCH"]:
            return role in ["ENGINEER", "ADMIN"]

        # Only admins can delete tickets
        if request.method == "DELETE":
            return role == "ADMIN"

        return False

    def has_object_permission(self, request, view, obj):

        user = request.user

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)
        role = getattr(profile, "role", None)

        if role == "ADMIN":
            return True

        if role == "ENGINEER":
            return obj.assigned_to == user

        if role == "EMPLOYEE":
            return obj.created_by == user and request.method in permissions.SAFE_METHODS

        return False