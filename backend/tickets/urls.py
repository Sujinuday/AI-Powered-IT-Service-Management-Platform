
from django.urls import path

from .views import (
    TicketListCreateView,
    TicketDetailView,
    TicketStatusUpdateView,
    TicketAssignmentView,
)

urlpatterns = [
    # List tickets or create a new ticket
    path(
        "",
        TicketListCreateView.as_view(),
        name="ticket-list-create",
    ),

    # View or update an individual ticket
    path(
        "<int:pk>/",
        TicketDetailView.as_view(),
        name="ticket-detail",
    ),

    # Update ticket status
    path(
        "<int:pk>/status/",
        TicketStatusUpdateView.as_view(),
        name="ticket-status-update",
    ),

    # Assign a ticket to an engineer (Admin only)
    path(
        "<int:pk>/assign/",
        TicketAssignmentView.as_view(),
        name="ticket-assignment",
    ),
]

