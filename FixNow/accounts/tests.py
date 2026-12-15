from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import CustomUser


class RegisterTestCase(APITestCase):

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