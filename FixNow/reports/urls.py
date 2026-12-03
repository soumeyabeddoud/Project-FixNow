
from django.urls import path
from . import views

urlpatterns = [
    path(
        "reports/",
        views.reports_list_create,
        name="reports-list-create",
    ),
    path(
        "reports/<int:report_id>/",
        views.report_detail,
        name="report-detail",
    ),
    path(
        "reports/<int:report_id>/additional-info/",
        views.submit_additional_info,
        name="submit-additional-info",
    ),
    path("student/dashboard/", views.student_dashboard, name="student-dashboard"),
    path("admin1/dashboard/", views.admin1_dashboard, name="admin1-dashboard"),
    path("admin2/dashboard/", views.admin2_dashboard, name="admin2-dashboard"),
]
