
from django.contrib.auth.models import User
from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from .serializers import RegisterSerializer, UserProfileSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)


class EngineerListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, "profile", None)

        if not request.user.is_superuser and (
            not profile or profile.role != "ADMIN"
        ):
            return Response(
                {"error": "Only admins can view engineers."},
                status=403
            )

        engineers = User.objects.filter(
            profile__role="ENGINEER"
        ).values("id", "username")

        return Response(list(engineers))
