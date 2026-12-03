from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import CustomUser
from assignments.models import Assignment
from reports.models import FaultReport


class AssignmentApiTests(APITestCase):
    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username="student",
            email="student@example.com",
            password="StrongPass123!",
        )
        self.admin1 = CustomUser.objects.create_user(
            username="admin-one",
            email="admin-one@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_1,
        )
        self.technician = CustomUser.objects.create_user(
            username="technician-one",
            email="technician-one@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.PLUMBER,
        )
        self.other_technician = CustomUser.objects.create_user(
            username="technician-two",
            email="technician-two@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.ELECTRICIAN,
        )

    def create_report(self):
        return FaultReport.objects.create(
            student=self.student,
            title="Repair request",
            description="The classroom equipment needs repair.",
            category="other",
            location="Room 8",
            status="Verified",
        )

    def create_assignment(self, technician=None):
        technician = technician or self.technician
        report = self.create_report()
        self.client.force_authenticate(user=self.admin1)
        response = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/assign/",
            {
                "technician_id": technician.id,
                "priority": "HIGH",
                "comment": "Please inspect this report.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return response.data["id"]

    def test_only_admin1_can_create_assignment_and_admin2_is_scoped(self):
        report = self.create_report()
        self.client.force_authenticate(user=self.student)
        response = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/assign/",
            {"technician_id": self.technician.id, "priority": "HIGH"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        first_assignment_id = self.create_assignment(self.technician)
        second_assignment_id = self.create_assignment(self.other_technician)

        self.client.force_authenticate(user=self.admin1)
        response = self.client.get(
            "/api/assignments/admin1/assignments/"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

        self.client.force_authenticate(user=self.technician)
        response = self.client.get("/api/assignments/admin2/assignments/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"],
            first_assignment_id,
        )

        response = self.client.get(
            f"/api/assignments/admin2/assignments/{second_assignment_id}/"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_assignment_transitions_require_acceptance_and_reasons(self):
        assignment_id = self.create_assignment()
        self.client.force_authenticate(user=self.technician)
        status_url = (
            f"/api/assignments/admin2/assignments/{assignment_id}/status/"
        )

        response = self.client.patch(
            status_url,
            {"status": "IN_PROGRESS"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.patch(
            status_url,
            {"status": "ACCEPTED"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.patch(
            status_url,
            {"status": "BLOCKED"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.patch(
            status_url,
            {"status": "BLOCKED", "comment": "Waiting for a spare part."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], Assignment.Status.BLOCKED)

    def test_declining_requires_a_reason_and_closes_assignment(self):
        assignment_id = self.create_assignment()
        self.client.force_authenticate(user=self.technician)
        status_url = (
            f"/api/assignments/admin2/assignments/{assignment_id}/status/"
        )

        response = self.client.patch(
            status_url,
            {"status": "DECLINED"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.patch(
            status_url,
            {"status": "DECLINED", "comment": "Outside my specialty."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], Assignment.Status.DECLINED)

    def test_schedule_validates_estimate_and_technician_ownership(self):
        assignment_id = self.create_assignment()
        schedule_url = (
            f"/api/assignments/admin2/assignments/{assignment_id}/schedule/"
        )

        self.client.force_authenticate(user=self.other_technician)
        response = self.client.patch(
            schedule_url,
            {
                "estimated_date": "2026-12-01T10:00:00Z",
                "estimated_duration_minutes": 60,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.client.force_authenticate(user=self.technician)
        response = self.client.patch(
            schedule_url,
            {
                "estimated_date": "2026-12-01T10:00:00Z",
                "estimated_duration_minutes": 60,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["estimated_duration_minutes"], 60)

    def test_carpentry_report_requires_carpenter_specialty(self):
        carpenter = CustomUser.objects.create_user(
            username="technician-carpenter",
            email="carpenter@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.CARPENTER,
        )
        report = FaultReport.objects.create(
            student=self.student,
            title="Broken wardrobe door",
            description="The wooden wardrobe door hinge came off.",
            category="carpentry",
            location="Room 15",
            status="Verified",
        )
        self.client.force_authenticate(user=self.admin1)

        mismatch = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/assign/",
            {"technician_id": self.technician.id, "priority": "MEDIUM"},
            format="json",
        )
        self.assertEqual(mismatch.status_code, status.HTTP_400_BAD_REQUEST)

        matched = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/assign/",
            {"technician_id": carpenter.id, "priority": "MEDIUM", "comment": "Fix hinge"},
            format="json",
        )
        self.assertEqual(matched.status_code, status.HTTP_201_CREATED)
        self.assertEqual(matched.data["technician"]["specialty"], "CARPENTER")
