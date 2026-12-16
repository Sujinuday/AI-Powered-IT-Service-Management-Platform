
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .permissions import TicketRolePermission
from .models import Ticket, TicketComment
from .serializers import (
    TicketSerializer,
    TicketCommentSerializer,
)


# Return tickets based on the logged-in user's role
def get_user_ticket_queryset(user):

    if user.is_superuser:
        return Ticket.objects.all()

    profile = getattr(user, "profile", None)

    if profile and profile.role == "ADMIN":
        return Ticket.objects.all()

    if profile and profile.role == "ENGINEER":
        return Ticket.objects.filter(assigned_to=user)

    return Ticket.objects.filter(created_by=user)


# List tickets and create new tickets
class TicketListCreateView(generics.ListCreateAPIView):

    serializer_class = TicketSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        TicketRolePermission
    ]

    def get_queryset(self):
        return get_user_ticket_queryset(self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


# View and update an individual ticket
class TicketDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = TicketSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        TicketRolePermission
    ]

    def get_queryset(self):
        return get_user_ticket_queryset(self.request.user)


# Update ticket status separately
class TicketStatusUpdateView(APIView):

    permission_classes = [
        permissions.IsAuthenticated,
        TicketRolePermission
    ]

    def patch(self, request, pk):

        ticket = get_object_or_404(
            get_user_ticket_queryset(request.user),
            pk=pk
        )

        self.check_object_permissions(request, ticket)

        new_status = request.data.get("status")

        valid_statuses = [
            choice[0] for choice in Ticket.STATUS_CHOICES
        ]

        if new_status not in valid_statuses:
            return Response(
                {
                    "error": "Invalid status.",
                    "allowed_statuses": valid_statuses
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket.status = new_status
        ticket.save(update_fields=["status", "updated_at"])

        return Response(
            {
                "message": "Ticket status updated successfully.",
                "ticket": TicketSerializer(ticket).data
            },
            status=status.HTTP_200_OK
        )


# Assign tickets to engineers (Admin only)
class TicketAssignmentView(APIView):

    permission_classes = [
        permissions.IsAuthenticated,
        TicketRolePermission
    ]

    def patch(self, request, pk):

        profile = getattr(request.user, "profile", None)

        if not request.user.is_superuser and (
            not profile or profile.role != "ADMIN"
        ):
            return Response(
                {"error": "Only admins can assign tickets."},
                status=status.HTTP_403_FORBIDDEN
            )

        ticket = get_object_or_404(Ticket, pk=pk)

        engineer_id = request.data.get("assigned_to")

        if not engineer_id:
            return Response(
                {"error": "Please provide an engineer ID."},
                status=status.HTTP_400_BAD_REQUEST
            )

        from django.contrib.auth.models import User

        engineer = get_object_or_404(User, pk=engineer_id)

        engineer_profile = getattr(engineer, "profile", None)

        if not engineer_profile or engineer_profile.role != "ENGINEER":
            return Response(
                {"error": "Selected user is not an engineer."},
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket.assigned_to = engineer
        ticket.save(update_fields=["assigned_to", "updated_at"])

        return Response(
            {
                "message": "Ticket assigned successfully.",
                "ticket": TicketSerializer(ticket).data
            },
            status=status.HTTP_200_OK
        )


# View and create comments for an accessible ticket
class TicketCommentListCreateView(APIView):

    permission_classes = [
        permissions.IsAuthenticated
    ]

    def get_ticket(self, request, pk):
        return get_object_or_404(
            get_user_ticket_queryset(request.user),
            pk=pk
        )

    def get(self, request, pk):

        ticket = self.get_ticket(request, pk)

        comments = TicketComment.objects.filter(
            ticket=ticket
        ).select_related("author")

        serializer = TicketCommentSerializer(
            comments,
            many=True
        )

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, pk):

        user = request.user
        profile = getattr(user, "profile", None)
        role = getattr(profile, "role", None)

        if not user.is_superuser and role not in [
            "EMPLOYEE",
            "ENGINEER",
            "ADMIN"
        ]:
            return Response(
                {"error": "You do not have permission to add comments."},
                status=status.HTTP_403_FORBIDDEN
            )

        ticket = self.get_ticket(request, pk)

        serializer = TicketCommentSerializer(
            data={
                **request.data,
                "ticket": ticket.pk
            }
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(
            ticket=ticket,
            author=user
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
