
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .permissions import TicketRolePermission
from .models import Ticket, TicketComment, TicketHistory
from .serializers import (
    TicketSerializer,
    TicketCommentSerializer,
    TicketHistorySerializer,
)


# Create a ticket history record
def create_ticket_history(
    ticket,
    user,
    action,
    description,
    old_value=None,
    new_value=None
):
    TicketHistory.objects.create(
        ticket=ticket,
        performed_by=user,
        action=action,
        description=description,
        old_value=old_value,
        new_value=new_value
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

    if profile and profile.role == "EMPLOYEE":
        return Ticket.objects.filter(created_by=user)

    return Ticket.objects.none()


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


# Update ticket status with valid transition rules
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

        allowed_transitions = {
            "OPEN": ["IN_PROGRESS"],
            "IN_PROGRESS": ["RESOLVED"],
            "RESOLVED": ["IN_PROGRESS", "CLOSED"],
            "CLOSED": []
        }

        current_status = ticket.status

        allowed_next_statuses = allowed_transitions.get(
            current_status, []
        )

        # Validate the requested transition
        if new_status not in allowed_next_statuses:
            return Response(
                {
                    "error": "Invalid status transition.",
                    "current_status": current_status,
                    "allowed_next_statuses": allowed_next_statuses
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update ticket status
        ticket.status = new_status

        ticket.save(
            update_fields=["status", "updated_at"]
        )

        # Record status change in ticket history
        create_ticket_history(
            ticket=ticket,
            user=request.user,
            action="STATUS_CHANGED",
            description=(
                f"Ticket status changed from "
                f"{current_status} to {new_status}."
            ),
            old_value=current_status,
            new_value=new_status
        )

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

        engineer = get_object_or_404(
            User,
            pk=engineer_id
        )

        engineer_profile = getattr(
            engineer,
            "profile",
            None
        )

        if (
            not engineer.is_active
            or not engineer_profile
            or engineer_profile.role != "ENGINEER"
        ):
            return Response(
                {"error": "Selected user is not an active engineer."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Store the previous engineer before changing assignment
        old_engineer = ticket.assigned_to

        # Assign the new engineer
        ticket.assigned_to = engineer

        ticket.save(
            update_fields=["assigned_to", "updated_at"]
        )

        # Record assignment in ticket history
        create_ticket_history(
            ticket=ticket,
            user=request.user,
            action="TICKET_ASSIGNED",
            description=f"Ticket assigned to {engineer.username}.",
            old_value=(
                old_engineer.username
                if old_engineer else "Unassigned"
            ),
            new_value=engineer.username
        )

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

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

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
# View ticket history for an accessible ticket
class TicketHistoryListView(APIView):

    permission_classes = [
        permissions.IsAuthenticated
    ]

    def get(self, request, pk):

        ticket = get_object_or_404(
            get_user_ticket_queryset(request.user),
            pk=pk
        )

        history = TicketHistory.objects.filter(
            ticket=ticket
        ).select_related("performed_by")

        serializer = TicketHistorySerializer(
            history,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )