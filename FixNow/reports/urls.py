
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
]
