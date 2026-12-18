
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status

from .models import Ticket, TicketComment, TicketHistory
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

    # 8. Admin can assign a ticket to an engineer
    def test_admin_can_assign_ticket_to_engineer(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/assign/",
            {"assigned_to": self.engineer.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.assigned_to,
            self.engineer
        )

    # 9. Engineer cannot update another engineer's ticket
    def test_engineer_cannot_update_unassigned_ticket_status(self):
        another_engineer = User.objects.create_user(
            username="another_engineer",
            password="testpass123"
        )

        UserProfile.objects.create(
            user=another_engineer,
            role="ENGINEER"
        )

        self.client.force_authenticate(user=another_engineer)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/status/",
            {"status": "RESOLVED"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # 10. Engineer can move OPEN ticket to IN_PROGRESS
    def test_engineer_can_start_open_ticket(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/status/",
            {"status": "IN_PROGRESS"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            "IN_PROGRESS"
        )

    # 11. Engineer cannot move OPEN ticket directly to CLOSED
    def test_engineer_cannot_close_open_ticket_directly(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.patch(
            f"/api/tickets/{self.ticket.id}/status/",
            {"status": "CLOSED"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.ticket.refresh_from_db()

        self.assertEqual(
            self.ticket.status,
            "OPEN"
        )

    # 12. Employee can comment on own ticket
    def test_employee_can_comment_on_own_ticket(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/comments/",
            {"message": "Employee is reporting the issue."},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    # 13. Engineer can comment on assigned ticket
    def test_engineer_can_comment_on_assigned_ticket(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/comments/",
            {"message": "Engineer is checking the issue."},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    # 14. Admin can comment on any ticket
    def test_admin_can_comment_on_any_ticket(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/tickets/{self.ticket.id}/comments/",
            {"message": "Admin reviewed this ticket."},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    # 15. Employee cannot view another employee's comments
    def test_employee_cannot_view_another_employee_comments(self):
        another_employee = User.objects.create_user(
            username="private_employee",
            password="testpass123"
        )

        UserProfile.objects.create(
            user=another_employee,
            role="EMPLOYEE"
        )

        another_ticket = Ticket.objects.create(
            title="Private Ticket",
            description="Private employee issue",
            category="SOFTWARE",
            priority="LOW",
            created_by=another_employee
        )

        TicketComment.objects.create(
            ticket=another_ticket,
            author=another_employee,
            message="This is a private comment."
        )

        self.client.force_authenticate(user=self.employee)

        response = self.client.get(
            f"/api/tickets/{another_ticket.id}/comments/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

class TicketHistoryTests(APITestCase):

    def setUp(self):
        self.employee = User.objects.create_user(
            username="history_employee",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=self.employee,
            role="EMPLOYEE"
        )

        self.engineer = User.objects.create_user(
            username="history_engineer",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=self.engineer,
            role="ENGINEER"
        )

        self.admin = User.objects.create_user(
            username="history_admin",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=self.admin,
            role="ADMIN"
        )

        self.ticket = Ticket.objects.create(
            title="History Test Ticket",
            description="Testing ticket history access",
            category="SOFTWARE",
            priority="HIGH",
            created_by=self.employee,
            assigned_to=self.engineer
        )

        TicketHistory.objects.create(
            ticket=self.ticket,
            performed_by=self.engineer,
            action="STATUS_CHANGED",
            description="Ticket status changed from OPEN to IN_PROGRESS.",
            old_value="OPEN",
            new_value="IN_PROGRESS"
        )

    # Employee can view history of own ticket
    def test_employee_can_view_own_ticket_history(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.get(
            f"/api/tickets/{self.ticket.id}/history/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # Assigned engineer can view ticket history
    def test_engineer_can_view_assigned_ticket_history(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.get(
            f"/api/tickets/{self.ticket.id}/history/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # Admin can view ticket history
    def test_admin_can_view_ticket_history(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            f"/api/tickets/{self.ticket.id}/history/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # Employee cannot view another employee's ticket history
    def test_employee_cannot_view_another_ticket_history(self):
        another_employee = User.objects.create_user(
            username="private_history_employee",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=another_employee,
            role="EMPLOYEE"
        )

        another_ticket = Ticket.objects.create(
            title="Private History Ticket",
            description="Private ticket",
            category="SOFTWARE",
            priority="LOW",
            created_by=another_employee
        )

        self.client.force_authenticate(user=self.employee)

        response = self.client.get(
            f"/api/tickets/{another_ticket.id}/history/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # Unassigned engineer cannot view ticket history
    def test_engineer_cannot_view_unassigned_ticket_history(self):
        another_engineer = User.objects.create_user(
            username="unassigned_history_engineer",
            password="testpass123"
        )
        UserProfile.objects.create(
            user=another_engineer,
            role="ENGINEER"
        )

        self.client.force_authenticate(user=another_engineer)

        response = self.client.get(
            f"/api/tickets/{self.ticket.id}/history/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
