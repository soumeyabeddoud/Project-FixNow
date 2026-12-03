from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import CustomUser
from reports.models import FaultReport
from assignments.models import Assignment


class FixNowWorkflowTests(APITestCase):
    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username="student",
            email="student@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.STUDENT,
        )
        self.admin1 = CustomUser.objects.create_user(
            username="admin1",
            email="admin1@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_1,
        )
        self.admin2 = CustomUser.objects.create_user(
            username="admin2",
            email="admin2@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.PLUMBER,
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_complete_workflow_and_student_ownership(self):
        self.authenticate(self.student)
        response = self.client.post("/api/reports/", {
            "title": "Leak in classroom",
            "description": "Water is leaking under the sink.",
            "category": "water",
            "location": "Building A Room 12",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        report_id = response.data["id"]

        other_student = CustomUser.objects.create_user(
            username="other",
            email="other@example.com",
            password="StrongPass123!",
        )
        self.authenticate(other_student)
        response = self.client.get(f"/api/reports/{report_id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.authenticate(self.admin1)
        response = self.client.post(
            f"/api/assignments/admin1/reports/{report_id}/verify/",
            {"comment": "Verified"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.post(
            f"/api/assignments/admin1/reports/{report_id}/assign/",
            {
                "technician_id": self.admin2.id,
                "priority": "HIGH",
                "comment": "Repair required",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        assignment_id = response.data["id"]

        self.authenticate(self.admin2)
        response = self.client.patch(
            f"/api/assignments/admin2/assignments/{assignment_id}/status/",
            {"status": "ACCEPTED", "comment": "Accepted"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.patch(
            f"/api/assignments/admin2/assignments/{assignment_id}/status/",
            {"status": "IN_PROGRESS", "comment": "Work started"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.patch(
            f"/api/assignments/admin2/assignments/{assignment_id}/status/",
            {"status": "RESOLVED", "comment": "Repair completed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.authenticate(self.admin1)
        response = self.client.post(
            f"/api/assignments/admin1/reports/{report_id}/confirm-resolution/",
            {"comment": "Confirmed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        report = FaultReport.objects.get(pk=report_id)
        self.assertEqual(report.status, "Resolved")

    def test_role_separation(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Broken door",
            description="The classroom door does not close.",
            category="other",
            location="Building B",
        )
        self.authenticate(self.student)
        response = self.client.get("/api/assignments/admin1/reports/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.authenticate(self.admin1)
        response = self.client.patch(
            f"/api/assignments/admin2/assignments/999/status/",
            {"status": "IN_PROGRESS"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin2_request_additional_info_workflow(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Electrical issue",
            description="The classroom outlet is damaged.",
            category="electricity",
            location="Building C",
            status="Verified",
        )
        assignment = Assignment.objects.create(
            report=report,
            assigned_to=self.admin2,
            assigned_by=self.admin1,
            status=Assignment.Status.IN_PROGRESS,
        )
        self.authenticate(self.admin2)
        response = self.client.patch(
            f"/api/assignments/admin2/assignments/{assignment.id}/status/",
            {"status": "BLOCKED", "comment": "Awaiting equipment"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_reports_are_scoped_by_role_and_student_fields_are_protected(self):
        own_report = FaultReport.objects.create(
            student=self.student,
            title="Leaking sink",
            description="Water leaks below the sink in the lab.",
            category="water",
            location="Lab 1",
        )
        other_student = CustomUser.objects.create_user(
            username="student-other",
            email="student-other@example.com",
            password="StrongPass123!",
        )
        other_report = FaultReport.objects.create(
            student=other_student,
            title="Broken light",
            description="The ceiling light does not turn on.",
            category="electricity",
            location="Room 4",
        )

        self.authenticate(self.student)
        response = self.client.get("/api/reports/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)
        self.assertEqual(response.data["results"][0]["id"], own_report.id)

        response = self.client.patch(
            f"/api/reports/{own_report.id}/",
            {"priority": "URGENT", "status": "Rejected"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        own_report.refresh_from_db()
        self.assertEqual(own_report.priority, "")
        self.assertEqual(own_report.status, "Submitted")

        self.authenticate(self.admin1)
        response = self.client.get("/api/assignments/admin1/reports/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

        self.authenticate(self.admin2)
        response = self.client.get(f"/api/reports/{own_report.id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(other_report.student_id, other_student.id)

    def test_report_filters_validate_dates_and_paginate_results(self):
        self.authenticate(self.admin1)
        response = self.client.get(
            "/api/assignments/admin1/reports/?created_after=not-a-date"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.get(
            "/api/assignments/admin1/reports/?status=NotAStatus"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_request_information_and_student_response_are_recorded(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Damaged outlet",
            description="The electrical outlet is damaged.",
            category="electricity",
            location="Room 9",
            status="Verified",
        )

        self.authenticate(self.admin1)
        response = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/request-info/",
            {"comment": "Please include a photo of the outlet."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Needs More Info")

        self.authenticate(self.student)
        response = self.client.post(
            f"/api/reports/{report.id}/additional-info/",
            {"comment": "Photo added; the outlet sparks when used."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Verified")

        response = self.client.get(
            f"/api/workflow/reports/{report.id}/history/"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(
            response.data["results"][-1]["new_status"],
            "Verified",
        )

    def test_admin1_rejection_requires_a_reason(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Duplicate report",
            description="This appears to duplicate an existing request.",
            category="other",
            location="Room 10",
        )
        self.authenticate(self.admin1)

        response = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/reject/",
            {"comment": "  "},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/reject/",
            {"comment": "Duplicate of an existing report."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Rejected")

    def test_delete_is_allowed_only_for_unreviewed_owned_reports(self):
        submitted = FaultReport.objects.create(
            student=self.student,
            title="Unreviewed issue",
            description="A broken item needs an initial inspection.",
            category="other",
            location="Room 11",
        )
        verified = FaultReport.objects.create(
            student=self.student,
            title="Reviewed issue",
            description="A broken item has already been checked.",
            category="other",
            location="Room 12",
            status="Verified",
        )
        self.authenticate(self.student)

        response = self.client.delete(f"/api/reports/{submitted.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(FaultReport.objects.filter(pk=submitted.id).exists())

        response = self.client.delete(f"/api/reports/{verified.id}/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_workflow_status_route_keeps_assignment_and_report_states_in_sync(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Classroom repair",
            description="The classroom door needs a technician visit.",
            category="other",
            location="Room 13",
            status="Assigned",
        )
        assignment = Assignment.objects.create(
            report=report,
            assigned_to=self.admin2,
            assigned_by=self.admin1,
            status=Assignment.Status.ACCEPTED,
        )
        self.authenticate(self.admin2)

        response = self.client.patch(
            f"/api/workflow/reports/{report.id}/status/",
            {"status": "In Progress", "comment": "Work started."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        assignment.refresh_from_db()
        report.refresh_from_db()
        self.assertEqual(assignment.status, Assignment.Status.IN_PROGRESS)
        self.assertEqual(report.status, "In Progress")

        response = self.client.patch(
            f"/api/workflow/reports/{report.id}/status/",
            {"status": "Resolved", "comment": "Repair completed."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        assignment.refresh_from_db()
        report.refresh_from_db()
        self.assertEqual(assignment.status, Assignment.Status.RESOLVED)
        self.assertEqual(report.status, "In Progress")
        self.assertEqual(response.data["assignment_status"], "RESOLVED")

    def test_admin1_workflow_status_uses_validated_transition_service(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Submitted inspection",
            description="A submitted issue is ready for initial verification.",
            category="other",
            location="Room 14",
        )
        self.authenticate(self.admin1)

        response = self.client.patch(
            f"/api/workflow/reports/{report.id}/status/",
            {"status": "Verified"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        report.refresh_from_db()
        self.assertEqual(report.status, "Verified")

        response = self.client.patch(
            f"/api/workflow/reports/{report.id}/status/",
            {"status": "Forwarded"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        report.refresh_from_db()
        self.assertEqual(report.status, "Verified")
