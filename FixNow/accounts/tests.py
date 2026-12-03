from rest_framework import status
from rest_framework.test import APITestCase
from .models import CustomUser


class RegisterTestCase(APITestCase):

    def test_api_root_lists_available_api_sections(self):
        response = self.client.get("/api/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["accounts"], "/api/accounts/")

    def test_accounts_root_lists_routes_without_exposing_users(self):
        response = self.client.get("/api/accounts/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["register"], "/api/accounts/register/")
        self.assertNotIn("users", response.data)

    def test_student_registration(self):

        data = {
            "username": "student1",
            "first_name": "Test",
            "last_name": "Student",
            "email": "student1@test.com",
            "password": "Test12345!"
        }

        response = self.client.post(
            "/api/accounts/register/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = CustomUser.objects.get(
            username="student1"
        )

        self.assertEqual(
            user.role,
            CustomUser.Role.STUDENT
        )

    def test_registration_cannot_assign_an_administrative_role(self):
        response = self.client.post(
            "/api/accounts/register/",
            {
                "username": "student2",
                "email": "student2@test.com",
                "password": "AnotherStrong123!",
                "role": "ADMIN_1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = CustomUser.objects.get(username="student2")
        self.assertEqual(user.role, CustomUser.Role.STUDENT)

    def test_login_returns_jwt_pair(self):
        CustomUser.objects.create_user(
            username="login-student",
            email="login-student@test.com",
            password="StrongPass123!",
        )

        response = self.client.post(
            "/api/accounts/login/",
            {"username": "login-student", "password": "StrongPass123!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
        )
        response = self.client.get("/api/accounts/profile/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "login-student")

    def test_profile_requires_authentication_and_exposes_current_user(self):
        response = self.client.get("/api/accounts/profile/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        user = CustomUser.objects.create_user(
            username="profile-student",
            email="profile-student@test.com",
            password="StrongPass123!",
        )
        self.client.force_authenticate(user=user)
        response = self.client.get("/api/accounts/profile/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["role"], CustomUser.Role.STUDENT)

    def test_only_admin1_can_create_admin2_accounts(self):
        payload = {
            "username": "new-technician",
            "email": "new-technician@test.com",
            "password": "Qz!88-secure-Admin#2026",
            "role": "ADMIN_2",
            "specialty": "PLUMBER",
        }
        student = CustomUser.objects.create_user(
            username="ordinary-student",
            email="ordinary-student@test.com",
            password="StrongPass123!",
        )
        self.client.force_authenticate(user=student)
        response = self.client.post(
            "/api/accounts/admin/create/",
            payload,
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        admin1 = CustomUser.objects.create_user(
            username="creator-admin",
            email="creator-admin@test.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_1,
        )
        self.client.force_authenticate(user=admin1)
        response = self.client.post(
            "/api/accounts/admin/create/",
            payload,
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["role"], CustomUser.Role.ADMIN_2)
        self.assertNotIn("password", response.data)

    def test_profile_update_persists_phone(self):
        user = CustomUser.objects.create_user(
            username="phone-student",
            email="phone-student@test.com",
            password="StrongPass123!",
        )
        self.client.force_authenticate(user=user)
        response = self.client.patch(
            "/api/accounts/profile/",
            {"phone": "0551234567"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone"], "0551234567")
        user.refresh_from_db()
        self.assertEqual(user.phone, "0551234567")
