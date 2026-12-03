
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema

from config.api_utils import paginated_response
from reports.models import FaultReport
from assignments.models import Assignment
from assignments.services import (
    change_assignment_status,
    change_report_status,
)
from .models import StatusHistory
from .serializers import (
    PaginatedStatusHistorySerializer,
    ReportStatusUpdateSerializer,
    StatusHistorySerializer,
)


class ReportHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Workflow"],
        summary="List status history for a report",
        responses=PaginatedStatusHistorySerializer,
    )
    def get(self, request, report_id):
        report = get_object_or_404(FaultReport, pk=report_id)
        role = getattr(request.user, "role", None)

        if role == "STUDENT":
            if report.student_id != request.user.id:
                return Response(
                    {"error": "You cannot view this report history."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        elif role == "ADMIN_2":
            if not Assignment.objects.filter(
                report=report,
                assigned_to=request.user,
            ).exists():
                return Response(
                    {"error": "You can only view history for your assigned reports."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        elif role != "ADMIN_1":
            return Response(
                {"error": "Permission denied."},
                status=status.HTTP_403_FORBIDDEN,
            )

        history = StatusHistory.objects.filter(report=report)
        return paginated_response(
            request,
            history,
            StatusHistorySerializer,
        )


class UpdateReportStatusView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Workflow"],
        summary="Update a report status",
        description="Applies role-specific transitions; Admin 1 reviews reports and assigned Admin 2 technicians progress work.",
        request=ReportStatusUpdateSerializer,
        responses={
            200: {
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                    "report_id": {"type": "integer"},
                    "old_status": {"type": "string"},
                    "new_status": {"type": "string"},
                    "assignment_status": {"type": "string"},
                },
            },
        },
    )
    @transaction.atomic
    def patch(self, request, report_id):
        role = getattr(request.user, "role", None)
        serializer = ReportStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        comment = serializer.validated_data.get("comment", "").strip()

        report = get_object_or_404(
            FaultReport.objects.select_for_update(),
            pk=report_id,
        )
        old_status = report.status

        if role == "ADMIN_1":
            if new_status not in [
                "Verified",
                "Rejected",
                "Needs More Info",
            ]:
                return Response(
                    {
                        "error": (
                            "Admin 1 can verify, reject, or request more "
                            "information. Use the assignment endpoint to "
                            "forward a report."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        elif role == "ADMIN_2":
            assignment = Assignment.objects.select_for_update().filter(
                report=report,
                assigned_to=request.user,
            ).first()

            if assignment is None:
                return Response(
                    {"error": "You are not assigned to this report."},
                    status=status.HTTP_403_FORBIDDEN,
                )

            assignment_status = {
                "In Progress": Assignment.Status.IN_PROGRESS,
                "Resolved": Assignment.Status.RESOLVED,
            }.get(new_status)
            if assignment_status is None:
                return Response(
                    {
                        "error": (
                            "Use assignment status values In Progress or "
                            "Resolved for technician updates."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        else:
            return Response(
                {"error": "Only Admin 1 or the assigned Admin 2 can update status."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if new_status in ["Rejected", "Needs More Info"] and not comment:
            return Response(
                {"error": "A comment is required for this status change."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            if role == "ADMIN_1":
                change_report_status(
                    report,
                    new_status,
                    request.user,
                    comment,
                )
            else:
                assignment = change_assignment_status(
                    assignment_id=assignment.id,
                    technician=request.user,
                    new_status=assignment_status,
                    comment=comment,
                )
        except DjangoValidationError as error:
            return Response(
                {"error": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report.refresh_from_db()
        response_data = {
            "message": "Report status updated successfully.",
            "report_id": report.id,
            "old_status": old_status,
            "new_status": report.status,
        }
        if role == "ADMIN_2":
            response_data["assignment_status"] = assignment.status

        return Response(response_data, status=status.HTTP_200_OK)
