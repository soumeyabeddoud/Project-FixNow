from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema

from config.api_utils import (
    filter_by_created_date,
    paginated_response,
)
from accounts.models import CustomUser
from reports.models import FaultReport
from reports.filters import filter_fault_reports
from assignments.models import Assignment
from workflow.models import StatusHistory

from .permissions import IsAdmin1, IsAdmin2
from .serializers import (
    TechnicianSerializer,
    PaginatedTechnicianSerializer,
    ReportForAdminSerializer,
    PaginatedReportForAdminSerializer,
    AssignmentSerializer,
    PaginatedAssignmentSerializer,
    PaginatedAssignmentHistorySerializer,
    AssignReportSerializer,
    AssignmentStatusSerializer,
    ScheduleSerializer,
    PrioritySerializer,
    ReportCommentSerializer,
    AssignmentStatusHistorySerializer,
)
from .services import (
    change_report_status,
    assign_report,
    change_assignment_status,
    confirm_resolution,
)


def validation_error_response(error):
    if hasattr(error, "messages"):
        message = error.messages
    else:
        message = str(error)

    return Response(
        {"error": message},
        status=status.HTTP_400_BAD_REQUEST
    )


# =========================================================
# ADMIN 1 - REPORTS
# =========================================================

class Admin1ReportsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="List all reports",
        operation_id="admin1_report_list",
        responses=PaginatedReportForAdminSerializer,
    )
    def get(self, request):
        reports = filter_fault_reports(
            FaultReport.objects.select_related("student").all(),
            request.query_params,
        ).order_by("-created_at")
        return paginated_response(
            request,
            reports,
            ReportForAdminSerializer,
            context={"request": request},
        )


class Admin1ReportDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Get report details",
        operation_id="admin1_report_detail",
        responses=ReportForAdminSerializer,
    )
    def get(self, request, report_id):
        report = get_object_or_404(
            FaultReport.objects.select_related("student"),
            pk=report_id
        )
        serializer = ReportForAdminSerializer(
            report,
            context={"request": request}
        )
        return Response(serializer.data)


class Admin1TechniciansView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="List active technicians",
        responses=PaginatedTechnicianSerializer,
    )
    def get(self, request):
        technicians = CustomUser.objects.filter(
            role="ADMIN_2",
            is_active=True
        ).order_by("first_name", "last_name")

        specialty = request.query_params.get("specialty")
        if specialty:
            technicians = technicians.filter(specialty=specialty.upper())

        return paginated_response(
            request,
            technicians,
            TechnicianSerializer,
        )


class Admin1AssignmentsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="List all assignments",
        responses=PaginatedAssignmentSerializer,
    )
    def get(self, request):
        assignments = Assignment.objects.select_related(
            "report",
            "assigned_to",
            "assigned_by",
        ).all()
        assignment_status = request.query_params.get("status")
        if assignment_status:
            assignment_status = assignment_status.upper()
            if assignment_status not in Assignment.Status.values:
                return Response(
                    {"status": ["Invalid assignment status filter."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            assignments = assignments.filter(status=assignment_status)
        assignments = filter_by_created_date(
            assignments,
            request.query_params,
        )
        return paginated_response(
            request,
            assignments,
            AssignmentSerializer,
        )


# =========================================================
# ADMIN 1 - REPORT ACTIONS
# =========================================================

class Admin1VerifyReportView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Verify a report",
        request=ReportCommentSerializer,
        responses=ReportForAdminSerializer,
    )
    def post(self, request, report_id):
        report = get_object_or_404(FaultReport, pk=report_id)
        serializer = ReportCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            change_report_status(
                report,
                "Verified",
                request.user,
                serializer.validated_data.get("comment", "")
            )
        except DjangoValidationError as error:
            return validation_error_response(error)

        report.refresh_from_db()
        return Response(
            ReportForAdminSerializer(report, context={"request": request}).data,
            status=status.HTTP_200_OK
        )


class Admin1PriorityView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Set report priority",
        request=PrioritySerializer,
        responses=ReportForAdminSerializer,
    )
    def patch(self, request, report_id):
        report = get_object_or_404(FaultReport, pk=report_id)

        if report.status != "Verified":
            return Response(
                {"error": "Priority can only be set on Verified reports."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = PrioritySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        report.priority = serializer.validated_data["priority"]
        report.save(update_fields=["priority"])

        return Response(ReportForAdminSerializer(report, context={"request": request}).data)


class Admin1AssignReportView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Assign a report to a technician",
        request=AssignReportSerializer,
        responses={201: AssignmentSerializer},
    )
    def post(self, request, report_id):
        serializer = AssignReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        technician = get_object_or_404(
            CustomUser,
            pk=serializer.validated_data["technician_id"]
        )

        try:
            assignment = assign_report(
                report_id=report_id,
                admin1=request.user,
                technician=technician,
                priority=serializer.validated_data["priority"],
                comment=serializer.validated_data.get("comment", "")
            )
        except FaultReport.DoesNotExist:
            return Response(
                {"error": "Report not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except DjangoValidationError as error:
            return validation_error_response(error)

        return Response(
            AssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED
        )


class Admin1RequestInfoView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Request more information from a student",
        request=ReportCommentSerializer,
        responses=ReportForAdminSerializer,
    )
    def post(self, request, report_id):
        report = get_object_or_404(FaultReport, pk=report_id)

        serializer = ReportCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.validated_data.get("comment", "")

        if not comment.strip():
            return Response(
                {"error": "A comment explaining the missing information is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            change_report_status(
                report,
                "Needs More Info",
                request.user,
                comment
            )
        except DjangoValidationError as error:
            return validation_error_response(error)

        report.refresh_from_db()
        return Response(ReportForAdminSerializer(report, context={"request": request}).data)


class Admin1RejectReportView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Reject a report",
        request=ReportCommentSerializer,
        responses=ReportForAdminSerializer,
    )
    def post(self, request, report_id):
        report = get_object_or_404(FaultReport, pk=report_id)

        serializer = ReportCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.validated_data.get("comment", "")
        if not comment.strip():
            return Response(
                {"error": "A rejection reason is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            change_report_status(
                report,
                "Rejected",
                request.user,
                comment
            )
        except DjangoValidationError as error:
            return validation_error_response(error)

        report.refresh_from_db()
        return Response(ReportForAdminSerializer(report, context={"request": request}).data)


class Admin1ConfirmResolutionView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="Confirm a technician's resolution",
        request=ReportCommentSerializer,
        responses=ReportForAdminSerializer,
    )
    def post(self, request, report_id):
        serializer = ReportCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            report = confirm_resolution(
                report_id=report_id,
                admin1=request.user,
                comment=serializer.validated_data.get("comment", "")
            )
        except FaultReport.DoesNotExist:
            return Response(
                {"error": "Report not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except DjangoValidationError as error:
            return validation_error_response(error)

        report.refresh_from_db()
        return Response(ReportForAdminSerializer(report, context={"request": request}).data)


class Admin1ReportHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin1]

    @extend_schema(
        tags=["Admin 1"],
        summary="List report status history",
        responses=PaginatedAssignmentHistorySerializer,
    )
    def get(self, request, report_id):
        report = get_object_or_404(FaultReport, pk=report_id)

        history = StatusHistory.objects.filter(
            report=report
        ).select_related("changed_by")

        return paginated_response(
            request,
            history,
            AssignmentStatusHistorySerializer,
        )


# =========================================================
# ADMIN 2 - ASSIGNMENTS
# =========================================================

class Admin2MyAssignmentsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin2]

    @extend_schema(
        tags=["Admin 2"],
        summary="List the current technician's assignments",
        operation_id="admin2_assignment_list",
        responses=PaginatedAssignmentSerializer,
    )
    def get(self, request):
        assignments = Assignment.objects.filter(
            assigned_to=request.user
        ).select_related(
            "report",
            "assigned_to",
            "assigned_by"
        )

        assignment_status = request.query_params.get("status")
        if assignment_status:
            assignment_status = assignment_status.upper()
            if assignment_status not in Assignment.Status.values:
                return Response(
                    {"status": ["Invalid assignment status filter."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            assignments = assignments.filter(
                status=assignment_status
            )

        assignments = filter_by_created_date(
            assignments,
            request.query_params,
        )
        return paginated_response(
            request,
            assignments,
            AssignmentSerializer,
        )


class Admin2AssignmentDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin2]

    @extend_schema(
        tags=["Admin 2"],
        summary="Get an assigned task",
        operation_id="admin2_assignment_detail",
        responses=AssignmentSerializer,
    )
    def get(self, request, assignment_id):
        assignment = get_object_or_404(
            Assignment.objects.select_related(
                "report",
                "assigned_to",
                "assigned_by"
            ),
            pk=assignment_id,
            assigned_to=request.user
        )

        return Response(AssignmentSerializer(assignment).data)


class Admin2UpdateAssignmentStatusView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin2]

    @extend_schema(
        tags=["Admin 2"],
        summary="Accept, decline, start, block, or resolve an assignment",
        request=AssignmentStatusSerializer,
        responses=AssignmentSerializer,
    )
    def patch(self, request, assignment_id):
        serializer = AssignmentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            assignment = change_assignment_status(
                assignment_id=assignment_id,
                technician=request.user,
                new_status=serializer.validated_data["status"],
                comment=serializer.validated_data.get("comment", "")
            )
        except Assignment.DoesNotExist:
            return Response(
                {"error": "Assignment not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except DjangoValidationError as error:
            return validation_error_response(error)

        return Response(AssignmentSerializer(assignment).data)


class Admin2ScheduleView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin2]

    @extend_schema(
        tags=["Admin 2"],
        summary="Set an assignment repair estimate",
        request=ScheduleSerializer,
        responses=AssignmentSerializer,
    )
    def patch(self, request, assignment_id):
        assignment = get_object_or_404(
            Assignment,
            pk=assignment_id,
            assigned_to=request.user
        )

        serializer = ScheduleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        assignment.estimated_date = serializer.validated_data["estimated_date"]
        assignment.estimated_duration_minutes = (
            serializer.validated_data["estimated_duration_minutes"]
        )

        comment = serializer.validated_data.get("comment")
        if comment is not None:
            assignment.comment = comment

        assignment.save()

        return Response(AssignmentSerializer(assignment).data)


class Admin2ReportHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin2]

    @extend_schema(
        tags=["Admin 2"],
        summary="List history for an assigned report",
        responses=PaginatedAssignmentHistorySerializer,
    )
    def get(self, request, assignment_id):
        assignment = get_object_or_404(
            Assignment,
            pk=assignment_id,
            assigned_to=request.user
        )

        history = StatusHistory.objects.filter(
            report=assignment.report
        ).select_related("changed_by")

        return paginated_response(
            request,
            history,
            AssignmentStatusHistorySerializer,
        )
