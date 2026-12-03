from django.urls import path
from . import views

urlpatterns = [
    # ADMIN 1
    path("admin1/reports/", views.Admin1ReportsView.as_view()),
    path("admin1/reports/<int:report_id>/", views.Admin1ReportDetailView.as_view()),
    path("admin1/technicians/", views.Admin1TechniciansView.as_view()),
    path("admin1/assignments/", views.Admin1AssignmentsView.as_view()),
    path("admin1/reports/<int:report_id>/verify/", views.Admin1VerifyReportView.as_view()),
    path("admin1/reports/<int:report_id>/priority/", views.Admin1PriorityView.as_view()),
    path("admin1/reports/<int:report_id>/assign/", views.Admin1AssignReportView.as_view()),
    path("admin1/reports/<int:report_id>/request-info/", views.Admin1RequestInfoView.as_view()),
    path("admin1/reports/<int:report_id>/reject/", views.Admin1RejectReportView.as_view()),
    path("admin1/reports/<int:report_id>/confirm-resolution/", views.Admin1ConfirmResolutionView.as_view()),
    path("admin1/reports/<int:report_id>/history/", views.Admin1ReportHistoryView.as_view()),

    # ADMIN 2
    path("admin2/assignments/", views.Admin2MyAssignmentsView.as_view()),
    path("admin2/assignments/<int:assignment_id>/", views.Admin2AssignmentDetailView.as_view()),
    path("admin2/assignments/<int:assignment_id>/status/", views.Admin2UpdateAssignmentStatusView.as_view()),
    path("admin2/assignments/<int:assignment_id>/schedule/", views.Admin2ScheduleView.as_view()),
    path("admin2/assignments/<int:assignment_id>/history/", views.Admin2ReportHistoryView.as_view()),
]
