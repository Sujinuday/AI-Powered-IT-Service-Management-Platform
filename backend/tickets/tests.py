
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status

from .models import Ticket
from users.models import UserProfile


class TicketSecurityTests(APITestCase):

    def setUp(self):
        # Create employee
        self.employee = User.objects.create_user(
            username="employee_test",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=self.employee,
            role="EMPLOYEE"
        )

        # Create engineer
        self.engineer = User.objects.create_user(
            username="engineer_test",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=self.engineer,
            role="ENGINEER"
        )

        # Create admin
        self.admin = User.objects.create_user(
            username="admin_test",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=self.admin,
            role="ADMIN"
        )

        # Create a ticket assigned to the engineer
        self.ticket = Ticket.objects.create(
            title="Test Laptop Issue",
            description="Laptop is not starting",
            category="HARDWARE",
            priority="HIGH",
            created_by=self.employee,
            assigned_to=self.engineer
        )

    # 1. Employee cannot update ticket status
    def test_employee_cannot_update_ticket_status(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/status/",
            {"status": "RESOLVED"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # 2. Engineer can view assigned tickets
    def test_engineer_can_view_assigned_ticket(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(len(response.data), 1)

    # 3. Admin can view all tickets
    def test_admin_can_view_all_tickets(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get("/api/tickets/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(len(response.data), 1)

    # 4. Employee cannot assign tickets
    def test_employee_cannot_assign_ticket(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/assign/",
            {"assigned_to": self.engineer.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # 5. Engineer cannot assign tickets
    def test_engineer_cannot_assign_ticket(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/assign/",
            {"assigned_to": self.engineer.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # 6. Employee cannot view another employee's ticket
    def test_employee_cannot_view_another_employee_ticket(self):
        another_employee = User.objects.create_user(
            username="another_employee",
            password="testpass123"
        )

        UserProfile.objects.create(
            user=another_employee,
            role="EMPLOYEE"
        )

        another_ticket = Ticket.objects.create(
            title="Private Ticket",
            description="Another employee ticket",
            category="SOFTWARE",
            priority="LOW",
            created_by=another_employee
        )

        self.client.force_authenticate(user=self.employee)

        response = self.client.get(
            f"/api/tickets/{another_ticket.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # 7. Engineer cannot view an unassigned ticket
    def test_engineer_cannot_view_unassigned_ticket(self):
        unassigned_ticket = Ticket.objects.create(
            title="Unassigned Ticket",
            description="This ticket has no assigned engineer",
            category="HARDWARE",
            priority="MEDIUM",
            created_by=self.employee
        )

        self.client.force_authenticate(user=self.engineer)

        response = self.client.get(
            f"/api/tickets/{unassigned_ticket.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
