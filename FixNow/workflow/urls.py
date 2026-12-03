from django.urls import path
from .views import ReportHistoryView, UpdateReportStatusView

urlpatterns = [
    path(
        "reports/<int:report_id>/history/",
        ReportHistoryView.as_view(),
        name="report-history",
    ),
    path(
        "reports/<int:report_id>/status/",
        UpdateReportStatusView.as_view(),
        name="update-report-status",
    ),
]