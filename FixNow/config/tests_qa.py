import io
import os
import shutil
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from accounts.models import CustomUser
from assignments.models import Assignment
from reports.models import FaultReport


def make_test_png(name="leak.png"):
    buf = io.BytesIO()
    Image.new("RGB", (16, 16), color=(25, 118, 210)).save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type="image/png")


def make_oversized_png(name="big.png"):
    raw = os.urandom(2000 * 2000 * 3)
    buf = io.BytesIO()
    Image.frombytes("RGB", (2000, 2000), raw).save(buf, format="PNG", compress_level=0)
    data = buf.getvalue()
    assert len(data) > 10 * 1024 * 1024
    return SimpleUploadedFile(name, data, content_type="image/png")


class FixNowQAComprehensiveTests(APITestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_dir = tempfile.mkdtemp(prefix="fixnow_qa_media_")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._media_dir, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username="qa_student",
            first_name="Sam",
            last_name="Student",
            email="qa_student@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.STUDENT,
        )
        self.other_student = CustomUser.objects.create_user(
            username="qa_student2",
            email="qa_student2@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.STUDENT,
        )
        self.admin1 = CustomUser.objects.create_user(
            username="qa_admin1",
            first_name="Ada",
            last_name="Admin",
            email="qa_admin1@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_1,
        )
        self.plumber = CustomUser.objects.create_user(
            username="qa_plumber",
            first_name="Paul",
            last_name="Plumber",
            email="qa_plumber@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.PLUMBER,
        )
        self.electrician = CustomUser.objects.create_user(
            username="qa_electrician",
            first_name="Eli",
            last_name="Electric",
            email="qa_electrician@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.ELECTRICIAN,
        )

    def auth_jwt(self, user):
        token = AccessToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(token)}")

    def test_public_docs_and_auth_guards_including_expired_token(self):
        for url in ["/api/", "/api/accounts/", "/api/schema/", "/api/docs/"]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, status.HTTP_200_OK, url)

        protected_gets = [
            "/api/accounts/profile/",
            "/api/reports/",
            "/api/student/dashboard/",
            "/api/admin1/dashboard/",
            "/api/admin2/dashboard/",
            "/api/assignments/admin1/reports/",
            "/api/assignments/admin1/technicians/",
            "/api/assignments/admin1/assignments/",
            "/api/assignments/admin2/assignments/",
        ]
        # No token -> 401
        self.client.credentials()
        for url in protected_gets:
            self.assertEqual(self.client.get(url).status_code, status.HTTP_401_UNAUTHORIZED, url)

        # Expired JWT token -> 401
        expired = AccessToken.for_user(self.student)
        expired.set_exp(lifetime=-timedelta(minutes=5))
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(expired)}")
        for url in protected_gets:
            self.assertEqual(self.client.get(url).status_code, status.HTTP_401_UNAUTHORIZED, url)

    def test_missing_fields_non_image_oversized_photo_and_nonexistent_ids(self):
        self.auth_jwt(self.student)

        # Missing/invalid fields on register, login, report create
        self.assertEqual(
            self.client.post("/api/accounts/register/", {"username": "x"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.post("/api/accounts/login/", {"username": "qa_student", "password": "wrong"}, format="json").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            self.client.post("/api/reports/", {"title": "ab", "description": "short"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        # Non-image file rejected -> 400
        bad_file = SimpleUploadedFile("not_image.txt", b"hello world", content_type="text/plain")
        resp = self.client.post(
            "/api/reports/",
            {
                "title": "Water pipe leak",
                "description": "Pipe leaking behind the sink in room 3.",
                "category": "water",
                "location": "Block A, Room 3",
                "photo": bad_file,
            },
            format="multipart",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("photo", resp.data)

        # Valid image but > 10 MB rejected -> 400
        valid_img = make_oversized_png("big.png")
        with override_settings(MEDIA_ROOT=self._media_dir):
            resp = self.client.post(
                "/api/reports/",
                {
                    "title": "Water pipe leak",
                    "description": "Pipe leaking behind the sink in room 3.",
                    "category": "water",
                    "location": "Block A, Room 3",
                    "photo": valid_img,
                },
                format="multipart",
            )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("photo", resp.data)

        # Nonexistent IDs -> 404
        for url in ["/api/reports/999999/", "/api/workflow/reports/999999/history/"]:
            self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.post("/api/reports/999999/additional-info/", {"comment": "Info"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.auth_jwt(self.admin1)
        for url in [
            "/api/assignments/admin1/reports/999999/",
            "/api/assignments/admin1/reports/999999/history/",
        ]:
            self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        for url, payload in [
            ("/api/assignments/admin1/reports/999999/verify/", {"comment": "ok"}),
            ("/api/assignments/admin1/reports/999999/assign/", {"technician_id": self.plumber.id, "priority": "HIGH"}),
            ("/api/assignments/admin1/reports/999999/request-info/", {"comment": "need photo"}),
            ("/api/assignments/admin1/reports/999999/reject/", {"comment": "invalid"}),
            ("/api/assignments/admin1/reports/999999/confirm-resolution/", {"comment": "done"}),
        ]:
            self.assertEqual(self.client.post(url, payload, format="json").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.patch("/api/assignments/admin1/reports/999999/priority/", {"priority": "HIGH"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.auth_jwt(self.plumber)
        self.assertEqual(self.client.get("/api/assignments/admin2/assignments/999999/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.get("/api/assignments/admin2/assignments/999999/history/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.patch("/api/assignments/admin2/assignments/999999/status/", {"status": "ACCEPTED"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.patch(
                "/api/assignments/admin2/assignments/999999/schedule/",
                {"estimated_date": "2026-12-10T10:00:00Z", "estimated_duration_minutes": 45},
                format="json",
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_scenario_a_full_lifecycle_with_photo_and_priority(self):
        with override_settings(MEDIA_ROOT=self._media_dir):
            # 1. Register new student
            reg = self.client.post(
                "/api/accounts/register/",
                {
                    "username": "e2e_student",
                    "first_name": "E2E",
                    "last_name": "Student",
                    "email": "e2e_student@example.com",
                    "password": "StrongPass123!",
                },
                format="json",
            )
            self.assertEqual(reg.status_code, status.HTTP_201_CREATED)

            # 2. Login + Refresh token
            login = self.client.post(
                "/api/accounts/login/",
                {"username": "e2e_student", "password": "StrongPass123!"},
                format="json",
            )
            self.assertEqual(login.status_code, status.HTTP_200_OK)
            refreshed = self.client.post(
                "/api/accounts/refresh/",
                {"refresh": login.data["refresh"]},
                format="json",
            )
            self.assertEqual(refreshed.status_code, status.HTTP_200_OK)
            self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refreshed.data['access']}")

            # 3. Create report with photo
            created = self.client.post(
                "/api/reports/",
                {
                    "title": "Sink pipe burst",
                    "description": "Water is flooding the floor under the bathroom sink.",
                    "category": "water",
                    "location": "Residence B, Room 204",
                    "photo": make_test_png("sink_burst.png"),
                },
                format="multipart",
            )
            self.assertEqual(created.status_code, status.HTTP_201_CREATED)
            self.assertTrue(created.data["photo"])
            report_id = created.data["id"]

            # 4. Admin 1 verify -> priority -> assign
            self.auth_jwt(self.admin1)
            v = self.client.post(
                f"/api/assignments/admin1/reports/{report_id}/verify/",
                {"comment": "Photo verified"},
                format="json",
            )
            self.assertEqual(v.status_code, status.HTTP_200_OK)
            self.assertTrue(v.data["photo"].startswith("http"))

            p = self.client.patch(
                f"/api/assignments/admin1/reports/{report_id}/priority/",
                {"priority": "URGENT"},
                format="json",
            )
            self.assertEqual(p.status_code, status.HTTP_200_OK)
            self.assertEqual(p.data["priority"], "URGENT")

            a = self.client.post(
                f"/api/assignments/admin1/reports/{report_id}/assign/",
                {"technician_id": self.plumber.id, "priority": "URGENT", "comment": "Urgent leak"},
                format="json",
            )
            self.assertEqual(a.status_code, status.HTTP_201_CREATED)
            assignment_id = a.data["id"]

            # 5. Admin 2 schedule -> accept -> in progress -> resolved
            self.auth_jwt(self.plumber)
            sched = self.client.patch(
                f"/api/assignments/admin2/assignments/{assignment_id}/schedule/",
                {"estimated_date": "2026-12-10T09:00:00Z", "estimated_duration_minutes": 45, "comment": "Bringing gasket"},
                format="json",
            )
            self.assertEqual(sched.status_code, status.HTTP_200_OK)

            for st, msg in [
                ("ACCEPTED", "On my way"),
                ("IN_PROGRESS", "Replacing pipe"),
                ("RESOLVED", "Pipe replaced and tested"),
            ]:
                r = self.client.patch(
                    f"/api/assignments/admin2/assignments/{assignment_id}/status/",
                    {"status": st, "comment": msg},
                    format="json",
                )
                self.assertEqual(r.status_code, status.HTTP_200_OK)

            # 6. Admin 1 confirms resolution
            self.auth_jwt(self.admin1)
            conf = self.client.post(
                f"/api/assignments/admin1/reports/{report_id}/confirm-resolution/",
                {"comment": "Confirmed clean"},
                format="json",
            )
            self.assertEqual(conf.status_code, status.HTTP_200_OK)
            self.assertEqual(conf.data["status"], "Resolved")

            # History reflects all transitions
            hist = self.client.get(f"/api/assignments/admin1/reports/{report_id}/history/")
            self.assertEqual(hist.status_code, status.HTTP_200_OK)
            statuses = [item["new_status"] for item in hist.data["results"]]
            self.assertEqual(statuses, ["Submitted", "Verified", "Forwarded", "Assigned", "In Progress", "Resolved"])

    def test_scenarios_d_and_e_decline_reassign_and_block_resume(self):
        report = FaultReport.objects.create(
            student=self.student,
            title="Corridor lighting down",
            description="All lights on the third floor corridor are out.",
            category="electricity",
            location="Block C, Floor 3",
            status="Verified",
        )
        second_elec = CustomUser.objects.create_user(
            username="qa_elec2",
            email="qa_elec2@example.com",
            password="StrongPass123!",
            role=CustomUser.Role.ADMIN_2,
            specialty=CustomUser.Specialty.ELECTRICIAN,
        )

        # Assign to first electrician -> declines -> returns report to Verified
        self.auth_jwt(self.admin1)
        a1 = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/assign/",
            {"technician_id": self.electrician.id, "priority": "HIGH"},
            format="json",
        )
        self.assertEqual(a1.status_code, status.HTTP_201_CREATED)
        self.auth_jwt(self.electrician)
        dec = self.client.patch(
            f"/api/assignments/admin2/assignments/{a1.data['id']}/status/",
            {"status": "DECLINED", "comment": "On leave today"},
            format="json",
        )
        self.assertEqual(dec.status_code, status.HTTP_200_OK)
        report.refresh_from_db()
        self.assertEqual(report.status, "Verified")

        # Reassign to second electrician -> accept -> block -> resume -> resolve -> confirm
        self.auth_jwt(self.admin1)
        a2 = self.client.post(
            f"/api/assignments/admin1/reports/{report.id}/assign/",
            {"technician_id": second_elec.id, "priority": "HIGH"},
            format="json",
        )
        self.assertEqual(a2.status_code, status.HTTP_201_CREATED)
        a2_id = a2.data["id"]

        self.auth_jwt(second_elec)
        self.assertEqual(
            self.client.patch(f"/api/assignments/admin2/assignments/{a2_id}/status/", {"status": "ACCEPTED"}, format="json").status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/assignments/admin2/assignments/{a2_id}/status/",
                {"status": "BLOCKED", "comment": "Waiting for breaker"},
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/assignments/admin2/assignments/{a2_id}/status/",
                {"status": "IN_PROGRESS", "comment": "Breaker arrived"},
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/assignments/admin2/assignments/{a2_id}/status/",
                {"status": "RESOLVED", "comment": "Fixed"},
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )

        self.auth_jwt(self.admin1)
        self.assertEqual(
            self.client.post(
                f"/api/assignments/admin1/reports/{report.id}/confirm-resolution/",
                {"comment": "Verified"},
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )

    def test_scenario_f_dashboards_filters_search_pagination_password_and_staff(self):
        # Create 22 reports for pagination (> PAGE_SIZE=20)
        for i in range(22):
            FaultReport.objects.create(
                student=self.student,
                title=f"Issue #{i} {'elevator' if i == 21 else 'water'}",
                description="Detailed description for pagination and search test.",
                category="elevator" if i == 21 else "water",
                location=f"Building {i}",
                status="Submitted",
            )

        # Student dashboard & pagination
        self.auth_jwt(self.student)
        sd = self.client.get("/api/student/dashboard/")
        self.assertEqual(sd.status_code, status.HTTP_200_OK)
        self.assertEqual(sd.data["total"], 22)

        p1 = self.client.get("/api/reports/?page=1")
        p2 = self.client.get("/api/reports/?page=2")
        self.assertEqual(p1.data["count"], 22)
        self.assertEqual(len(p1.data["results"]), 20)
        self.assertEqual(len(p2.data["results"]), 2)

        # Search + filter
        srch = self.client.get("/api/reports/?search=elevator&category=elevator")
        self.assertEqual(srch.status_code, status.HTTP_200_OK)
        self.assertEqual(srch.data["count"], 1)

        # Admin 1 dashboard, technicians filter, staff create
        self.auth_jwt(self.admin1)
        a1d = self.client.get("/api/admin1/dashboard/")
        self.assertEqual(a1d.status_code, status.HTTP_200_OK)
        self.assertEqual(a1d.data["total_reports"], 22)

        techs = self.client.get("/api/assignments/admin1/technicians/?specialty=PLUMBER")
        self.assertEqual(techs.status_code, status.HTTP_200_OK)
        self.assertEqual(techs.data["count"], 1)

        new_admin1 = self.client.post(
            "/api/accounts/admin/create/",
            {
                "username": "qa_admin1_second",
                "email": "qa_admin1_second@example.com",
                "password": "StrongPass123!",
                "role": "ADMIN_1",
            },
            format="json",
        )
        self.assertEqual(new_admin1.status_code, status.HTTP_201_CREATED)

        # Admin 2 dashboard
        self.auth_jwt(self.plumber)
        a2d = self.client.get("/api/admin2/dashboard/")
        self.assertEqual(a2d.status_code, status.HTTP_200_OK)
        self.assertEqual(a2d.data["total"], 0)

        # Role mismatches -> 403
        self.assertEqual(self.client.get("/api/student/dashboard/").status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get("/api/admin1/dashboard/").status_code, status.HTTP_403_FORBIDDEN)
        self.auth_jwt(self.student)
        self.assertEqual(self.client.get("/api/admin2/dashboard/").status_code, status.HTTP_403_FORBIDDEN)

        # Password change returns fresh tokens and rejects old password
        pw = self.client.post(
            "/api/accounts/password/change/",
            {"old_password": "StrongPass123!", "new_password": "NewStrongPass456!"},
            format="json",
        )
        self.assertEqual(pw.status_code, status.HTTP_200_OK)
        self.assertIn("access", pw.data)
        self.assertEqual(
            self.client.post(
                "/api/accounts/login/",
                {"username": "qa_student", "password": "StrongPass123!"},
                format="json",
            ).status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            self.client.post(
                "/api/accounts/login/",
                {"username": "qa_student", "password": "NewStrongPass456!"},
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )

    def test_worker_role_is_rejected_on_creation_and_forbidden_on_protected_routes(self):
        # Public register ignores WORKER and creates STUDENT
        reg = self.client.post(
            "/api/accounts/register/",
            {
                "username": "worker_reg",
                "email": "worker_reg@example.com",
                "password": "StrongPass123!",
                "role": "WORKER",
            },
            format="json",
        )
        self.assertEqual(reg.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CustomUser.objects.get(username="worker_reg").role, CustomUser.Role.STUDENT)

        # Admin 1 cannot create WORKER via /api/accounts/admin/create/
        self.auth_jwt(self.admin1)
        create_worker = self.client.post(
            "/api/accounts/admin/create/",
            {
                "username": "bad_worker",
                "email": "bad_worker@example.com",
                "password": "StrongPass123!",
                "role": "WORKER",
            },
            format="json",
        )
        self.assertEqual(create_worker.status_code, status.HTTP_400_BAD_REQUEST)

        # Legacy WORKER user in DB is forbidden (403) on all role-scoped routes
        legacy_worker = CustomUser(
            username="legacy_worker",
            email="legacy_worker@example.com",
            role="WORKER",
        )
        legacy_worker.set_password("StrongPass123!")
        CustomUser.objects.bulk_create([legacy_worker])
        legacy_worker = CustomUser.objects.get(username="legacy_worker")

        report = FaultReport.objects.create(
            student=self.student,
            title="Test report",
            description="Testing legacy WORKER role isolation.",
            category="other",
            location="Room 1",
        )
        self.auth_jwt(legacy_worker)
        for url in [
            "/api/reports/",
            f"/api/reports/{report.id}/",
            "/api/student/dashboard/",
            "/api/admin1/dashboard/",
            "/api/admin2/dashboard/",
            "/api/assignments/admin1/reports/",
            "/api/assignments/admin2/assignments/",
            f"/api/workflow/reports/{report.id}/history/",
        ]:
            self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN, url)

        self.assertEqual(
            self.client.post(
                "/api/reports/",
                {
                    "title": "Blocked",
                    "description": "Worker cannot create reports.",
                    "category": "other",
                    "location": "Room 1",
                },
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/workflow/reports/{report.id}/status/",
                {"status": "Verified"},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
