
from django.urls import path

from .views import (
    TicketListCreateView,
    TicketDetailView,
    TicketStatusUpdateView,
    TicketAssignmentView,
    TicketCommentListCreateView,
    TicketHistoryListView,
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

    # Assign a ticket to an engineer
    path(
        "<int:pk>/assign/",
        TicketAssignmentView.as_view(),
        name="ticket-assignment",
    ),

    # View or create ticket comments
    path(
        "<int:pk>/comments/",
        TicketCommentListCreateView.as_view(),
        name="ticket-comments",
    ),

    # View history for a ticket
    path(
        "<int:pk>/history/",
        TicketHistoryListView.as_view(),
        name="ticket-history",
    ),
]
