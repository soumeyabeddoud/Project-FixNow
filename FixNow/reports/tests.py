
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import CustomUser
from .models import FaultReport


class FaultReportTests(APITestCase):

    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username="student_test",
            password="test12345",
            role="STUDENT",
        )

        self.other_student = CustomUser.objects.create_user(
            username="student_test2",
            password="test12345",
            role="STUDENT",
        )

        self.admin1 = CustomUser.objects.create_user(
            username="admin1_test",
            password="test12345",
            role="ADMIN_1",
        )

        self.admin2 = CustomUser.objects.create_user(
            username="admin2_test",
            password="test12345",
            role="ADMIN_2",
        )

        self.report = FaultReport.objects.create(
            student=self.student,
            title="Water leak",
            description="Water is leaking",
            category="water",
            location="Building A",
        )
        self.other_report = FaultReport.objects.create(
            student=self.other_student,
            title="Electricity problem",
            description="No electricity",
            category="electricity",
            location="Building B",
        )
        self.list_url = reverse("reports-list-create")

        self.detail_url = reverse(
            "report-detail",
            args=[self.report.id],
        )

    # 1. Student can create a report
    def test_student_can_create_report(self):
        self.client.force_authenticate(user=self.student)

        response = self.client.post(
            self.list_url,
            {
                "title": "Broken elevator",
                "description": "Elevator is not working",
                "category": "elevator",
                "location": "Building B",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(FaultReport.objects.count(), 3)

    # 2. Admin cannot create a report
    def test_admin_cannot_create_report(self):
        self.client.force_authenticate(user=self.admin1)

        response = self.client.post(
            self.list_url,
            {
                "title": "Test",
                "description": "Test description",
                "category": "water",
                "location": "Building A",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # 3. Student sees only their own reports
    def test_student_sees_only_own_reports(self):
        self.client.force_authenticate(user=self.student)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(response.data["count"], 1)

    # 4. ADMIN_1 can see all reports
    def test_admin1_can_see_all_reports(self):
        self.client.force_authenticate(user=self.admin1)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(response.data["count"], 2)

    # 5. ADMIN_2 can see all reports
    def test_admin2_can_see_all_reports(self):
        self.client.force_authenticate(user=self.admin2)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(response.data["count"], 2)

    # 6. Student cannot view another student's report
    def test_student_cannot_view_other_student_report(self):
        self.client.force_authenticate(user=self.other_student)

        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # 7. Admin can view report details
    def test_admin_can_view_report_details(self):
        self.client.force_authenticate(user=self.admin1)

        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    # 8. Student cannot set priority
    def test_student_cannot_set_priority(self):
        self.client.force_authenticate(user=self.student)

        response = self.client.post(
            self.list_url,
            {
                "title": "Broken elevator",
                "description": "Elevator is not working",
                "category": "elevator",
                "location": "Building B",
                "priority": "URGENT",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            response.data["report"]["priority"],
            "",
        )

    # 9. ADMIN_2 can update priority
    def test_admin2_can_update_priority(self):
        self.client.force_authenticate(user=self.admin2)

        response = self.client.patch(
            self.detail_url,
            {"priority": "HIGH"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.report.refresh_from_db()

        self.assertEqual(self.report.priority, "HIGH")

    # 10. ADMIN_1 cannot update priority
    def test_admin1_cannot_update_priority(self):
        self.client.force_authenticate(user=self.admin1)

        response = self.client.patch(
            self.detail_url,
            {"priority": "URGENT"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
