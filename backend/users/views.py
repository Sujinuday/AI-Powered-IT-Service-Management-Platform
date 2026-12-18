
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from .serializers import RegisterSerializer, UserProfileSerializer


def is_admin(user):
    profile = getattr(user, "profile", None)
    return user.is_superuser or (
        profile is not None and profile.role == "ADMIN"
    )


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, "profile", None)

        if not profile:
            return Response(
                {"error": "User profile not found."},
                status=404
            )

        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)


class EngineerListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not is_admin(request.user):
            return Response(
                {"error": "Only admins can view engineers."},
                status=403
            )

        engineers = User.objects.filter(
            profile__role="ENGINEER",
            is_active=True
        ).values("id", "username")

        return Response(list(engineers))


# Admin: View all users
class AdminUserListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not is_admin(request.user):
            return Response(
                {"error": "Only admins can view users."},
                status=403
            )

        users = User.objects.select_related("profile").all().order_by("id")

        user_data = []

        for user in users:
            user_profile = getattr(user, "profile", None)

            user_data.append({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user_profile.role if user_profile else "NO PROFILE",
                "is_active": user.is_active
            })

        return Response(user_data)


# Admin: Activate or deactivate a user
class AdminUserStatusUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        if not is_admin(request.user):
            return Response(
                {"error": "Only admins can update user status."},
                status=403
            )

        user = get_object_or_404(User, pk=pk)

        if user.id == request.user.id:
            return Response(
                {"error": "You cannot deactivate your own account."},
                status=400
            )

        is_active = request.data.get("is_active")

        if not isinstance(is_active, bool):
            return Response(
                {"error": "is_active must be true or false."},
                status=400
            )

        user.is_active = is_active
        user.save(update_fields=["is_active"])

        return Response({
            "message": "User status updated successfully.",
            "id": user.id,
            "username": user.username,
            "is_active": user.is_active
        })


# Admin: Change Employee or Engineer role
class AdminUserRoleUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        if not is_admin(request.user):
            return Response(
                {"error": "Only admins can change user roles."},
                status=403
            )

        user = get_object_or_404(User, pk=pk)

        if user.id == request.user.id:
            return Response(
                {"error": "You cannot change your own role."},
                status=400
            )

        if user.is_superuser:
            return Response(
                {"error": "Superuser roles cannot be changed here."},
                status=400
            )

        new_role = request.data.get("role")

        allowed_roles = ["EMPLOYEE", "ENGINEER"]

        if new_role not in allowed_roles:
            return Response(
                {
                    "error": "Role must be EMPLOYEE or ENGINEER."
                },
                status=400
            )

        user_profile = getattr(user, "profile", None)

        if not user_profile:
            return Response(
                {"error": "User profile not found."},
                status=404
            )

        user_profile.role = new_role
        user_profile.save(update_fields=["role"])

        return Response({
            "message": "User role updated successfully.",
            "id": user.id,
            "username": user.username,
            "role": user_profile.role
        })
