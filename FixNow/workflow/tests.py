from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import CustomUser
from assignments.models import Assignment
from reports.models import FaultReport
from workflow.models import StatusHistory


class WorkflowApiTests(APITestCase):
    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username="wf-student",
            email="wf-student@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.STUDENT,
        )
        self.other_student = CustomUser.objects.create_user(
            username="wf-other-student",
            email="wf-other-student@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.STUDENT,
        )
        self.admin1 = CustomUser.objects.create_user(
            username="wf-admin1",
            email="wf-admin1@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_1,
        )
        self.tech_assigned = CustomUser.objects.create_user(
            username="wf-tech1",
            email="wf-tech1@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.CARPENTER,
        )
        self.tech_other = CustomUser.objects.create_user(
            username="wf-tech2",
            email="wf-tech2@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.PLUMBER,
        )
        self.report = FaultReport.objects.create(
            student=self.student,
            title="Broken residence door",
            description="The main door hinge in block B is broken.",
            category="carpentry",
            location="Block B, Floor 2",
            status="Submitted",
        )
        StatusHistory.objects.create(
            report=self.report,
            old_status="",
            new_status="Submitted",
            changed_by=self.student,
            comment="Report submitted.",
        )

    def test_history_access_is_scoped_by_role_and_assignment(self):
        url = f"/api/workflow/reports/{self.report.id}/history/"

        self.client.force_authenticate(user=self.other_student)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.tech_other)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)

        Assignment.objects.create(
            report=self.report,
            assigned_to=self.tech_assigned,
            assigned_by=self.admin1,
            status=Assignment.Status.ASSIGNED,
        )
        self.client.force_authenticate(user=self.tech_assigned)
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 1)

        self.client.force_authenticate(user=self.student)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=self.admin1)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)

    def test_status_update_permissions_and_required_comments(self):
        url = f"/api/workflow/reports/{self.report.id}/status/"

        self.client.force_authenticate(user=self.student)
        self.assertEqual(
            self.client.patch(url, {"status": "Verified"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.admin1)
        self.assertEqual(
            self.client.patch(url, {"status": "Rejected", "comment": "   "}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.patch(url, {"status": "Verified", "comment": "Checked"}, format="json").status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(
                url,
                {"status": "Needs More Info", "comment": "Please add door number."},
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )
        self.report.refresh_from_db()
        self.assertEqual(self.report.status, "Needs More Info")
