
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import UserProfile


class AdminUserManagementTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Create Employee
        self.employee = User.objects.create_user(
            username="test_employee",
            password="testpassword123"
        )
        UserProfile.objects.create(
            user=self.employee,
            role="EMPLOYEE"
        )

        # Create Engineer
        self.engineer = User.objects.create_user(
            username="test_engineer",
            password="testpassword123"
        )
        UserProfile.objects.create(
            user=self.engineer,
            role="ENGINEER"
        )

        # Create Admin
        self.admin = User.objects.create_user(
            username="test_admin",
            password="testpassword123"
        )
        UserProfile.objects.create(
            user=self.admin,
            role="ADMIN"
        )

    # Test 1: Employee cannot view all users
    def test_employee_cannot_view_all_users(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.get("/api/users/admin/users/")

        self.assertEqual(response.status_code, 403)

    # Test 2: Engineer cannot view all users
    def test_engineer_cannot_view_all_users(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.get("/api/users/admin/users/")

        self.assertEqual(response.status_code, 403)

    # Test 3: Admin can view all users
    def test_admin_can_view_all_users(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get("/api/users/admin/users/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 3)

    # Test 4: Employee cannot deactivate another user
    def test_employee_cannot_deactivate_user(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.patch(
            f"/api/users/admin/users/{self.engineer.id}/status/",
            {"is_active": False},
            format="json"
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(self.engineer.is_active)

    # Test 5: Engineer cannot deactivate another user
    def test_engineer_cannot_deactivate_user(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.patch(
            f"/api/users/admin/users/{self.employee.id}/status/",
            {"is_active": False},
            format="json"
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(self.employee.is_active)

    # Test 6: Admin cannot deactivate their own account
    def test_admin_cannot_deactivate_own_account(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/users/admin/users/{self.admin.id}/status/",
            {"is_active": False},
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertTrue(self.admin.is_active)
    
class AdminUserRoleUpdateTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.employee = User.objects.create_user(
            username="role_employee",
            password="testpassword123"
        )
        UserProfile.objects.create(
            user=self.employee,
            role="EMPLOYEE"
        )

        self.engineer = User.objects.create_user(
            username="role_engineer",
            password="testpassword123"
        )
        UserProfile.objects.create(
            user=self.engineer,
            role="ENGINEER"
        )

        self.admin = User.objects.create_user(
            username="role_admin",
            password="testpassword123"
        )
        UserProfile.objects.create(
            user=self.admin,
            role="ADMIN"
        )

    # Admin can promote an Employee to Engineer
    def test_admin_can_change_employee_to_engineer(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/users/admin/users/{self.employee.id}/role/",
            {"role": "ENGINEER"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.employee.profile.refresh_from_db()
        self.assertEqual(self.employee.profile.role, "ENGINEER")

    # Admin can change Engineer to Employee
    def test_admin_can_change_engineer_to_employee(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/users/admin/users/{self.engineer.id}/role/",
            {"role": "EMPLOYEE"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.engineer.profile.refresh_from_db()
        self.assertEqual(self.engineer.profile.role, "EMPLOYEE")

    # Employee cannot change roles
    def test_employee_cannot_change_user_role(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.patch(
            f"/api/users/admin/users/{self.engineer.id}/role/",
            {"role": "EMPLOYEE"},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

    # Engineer cannot change roles
    def test_engineer_cannot_change_user_role(self):
        self.client.force_authenticate(user=self.engineer)

        response = self.client.patch(
            f"/api/users/admin/users/{self.employee.id}/role/",
            {"role": "ENGINEER"},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

    # Admin cannot change their own role
    def test_admin_cannot_change_own_role(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/users/admin/users/{self.admin.id}/role/",
            {"role": "EMPLOYEE"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    # Invalid roles are rejected
    def test_invalid_role_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/users/admin/users/{self.employee.id}/role/",
            {"role": "SUPERUSER"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    # Superuser accounts are protected
    def test_superuser_role_cannot_be_changed(self):
        superuser = User.objects.create_superuser(
            username="test_superuser",
            email="super@example.com",
            password="testpassword123"
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/users/admin/users/{superuser.id}/role/",
            {"role": "ENGINEER"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)
    
