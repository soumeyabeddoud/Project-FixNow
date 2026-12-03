from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import (
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)
from drf_spectacular.types import OpenApiTypes

from config.api_utils import paginated_response
from assignments.models import Assignment
from workflow.models import StatusHistory
from assignments.services import change_report_status
from .models import FaultReport
from .filters import filter_fault_reports
from .serializers import (
    FaultReportCreateSerializer,
    FaultReportSerializer,
    AdditionalInfoSerializer,
    PaginatedFaultReportSerializer,
)


def _can_view_report(user, report):
    if user.role == "ADMIN_1":
        return True
    if user.role == "ADMIN_2":
        return Assignment.objects.filter(
            report=report,
            assigned_to=user,
        ).exists()
    return (
        user.role == "STUDENT"
        and report.student_id == user.id
    )


@extend_schema_view(
    get=extend_schema(
        tags=["Reports"],
        summary="List reports visible to the current user",
        description="Students see their own reports, Admin 1 sees all reports, and Admin 2 sees reports assigned to them.",
        operation_id="report_list",
        responses=PaginatedFaultReportSerializer,
    ),
    post=extend_schema(
        tags=["Reports"],
        summary="Create a student report",
        operation_id="report_create",
        request=FaultReportCreateSerializer,
        responses={201: FaultReportSerializer},
    ),
)
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def reports_list_create(request):
    if request.method == "GET":
        reports = FaultReport.objects.select_related("student").all()
        if request.user.role == "STUDENT":
            reports = reports.filter(student=request.user)
        elif request.user.role == "ADMIN_2":
            reports = reports.filter(
                assignments__assigned_to=request.user
            ).distinct()
        elif request.user.role != "ADMIN_1":
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        reports = filter_fault_reports(
            reports,
            request.query_params,
        ).order_by("-created_at")
        return paginated_response(
            request,
            reports,
            FaultReportSerializer,
            context={"request": request},
        )

    if request.user.role != "STUDENT":
        return Response(
            {"detail": "Only students can create reports."},
            status=status.HTTP_403_FORBIDDEN,
        )
    serializer = FaultReportCreateSerializer(
        data=request.data,
        context={"request": request},
    )
    serializer.is_valid(raise_exception=True)
    report = serializer.save(student=request.user)
    StatusHistory.objects.create(
        report=report,
        old_status="",
        new_status=report.status,
        changed_by=request.user,
        comment="Report submitted.",
    )
    return Response(
        FaultReportSerializer(report, context={"request": request}).data,
        status=status.HTTP_201_CREATED,
    )


@extend_schema_view(
    get=extend_schema(
        tags=["Reports"],
        summary="Get a report",
        operation_id="report_detail",
        responses=FaultReportSerializer,
    ),
    patch=extend_schema(
        tags=["Reports"],
        summary="Update an owned report",
        operation_id="report_update",
        description="Only the owning student can edit a report before review or while more information is requested.",
        request=FaultReportSerializer,
        responses=FaultReportSerializer,
    ),
    delete=extend_schema(
        tags=["Reports"],
        summary="Delete an unreviewed report",
        operation_id="report_delete",
        description="Only the owning student can delete a report while its status is Submitted.",
        responses={
            204: OpenApiResponse(
                description="Report deleted. The response has no body.",
            ),
        },
    ),
)
@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def report_detail(request, report_id):
    report = get_object_or_404(FaultReport, pk=report_id)
    if not _can_view_report(request.user, report):
        return Response({"detail": "You cannot view this report."}, status=status.HTTP_403_FORBIDDEN)

    if request.method == "GET":
        return Response(FaultReportSerializer(report, context={"request": request}).data)

    if request.user.role != "STUDENT" or report.student_id != request.user.id:
        return Response({"detail": "Only the owning student can modify this report."}, status=status.HTTP_403_FORBIDDEN)
    if report.status not in ["Submitted", "Needs More Info"]:
        return Response(
            {"detail": "This report can only be updated before verification or after an information request."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if request.method == "DELETE":
        if report.status != "Submitted":
            return Response({"detail": "Only a submitted report can be deleted."}, status=status.HTTP_400_BAD_REQUEST)
        report.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = FaultReportSerializer(
        report,
        data=request.data,
        partial=True,
        context={"request": request},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@extend_schema(
    tags=["Reports"],
    summary="Provide requested report information",
    request=AdditionalInfoSerializer,
    responses=FaultReportSerializer,
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def submit_additional_info(request, report_id):
    report = get_object_or_404(FaultReport, pk=report_id)
    if request.user.role != "STUDENT" or report.student_id != request.user.id:
        return Response({"detail": "Only the owning student can submit additional information."}, status=status.HTTP_403_FORBIDDEN)
    if report.status != "Needs More Info":
        return Response(
            {"detail": "Additional information can only be submitted when requested."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    serializer = AdditionalInfoSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        change_report_status(
            report,
            "Verified",
            request.user,
            serializer.validated_data["comment"],
        )
    except DjangoValidationError as error:
        return Response({"detail": error.messages}, status=status.HTTP_400_BAD_REQUEST)
    report.refresh_from_db()
    return Response(FaultReportSerializer(report, context={"request": request}).data)


@extend_schema(
    tags=["Dashboards"],
    summary="Get student report counts",
    responses=OpenApiTypes.OBJECT,
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_dashboard(request):
    if request.user.role != "STUDENT":
        return Response({"detail": "Only students can access this dashboard."}, status=status.HTTP_403_FORBIDDEN)
    reports = FaultReport.objects.filter(student=request.user)
    return Response({
        "total": reports.count(),
        "submitted": reports.filter(status="Submitted").count(),
        "under_review": reports.filter(status__in=["Verified", "Needs More Info", "Forwarded", "Assigned", "In Progress"]).count(),
        "resolved": reports.filter(status="Resolved").count(),
        "rejected": reports.filter(status="Rejected").count(),
    })


@extend_schema(
    tags=["Dashboards"],
    summary="Get Admin 1 report counts",
    responses=OpenApiTypes.OBJECT,
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin1_dashboard(request):
    if request.user.role != "ADMIN_1":
        return Response({"detail": "Only Admin 1 can access this dashboard."}, status=status.HTTP_403_FORBIDDEN)
    reports = FaultReport.objects.all()
    assignments = Assignment.objects.all()
    return Response({
        "total_reports": reports.count(),
        "submitted": reports.filter(status="Submitted").count(),
        "under_review": reports.filter(status__in=["Verified", "Needs More Info", "Forwarded", "Assigned", "In Progress"]).count(),
        "resolved": reports.filter(status="Resolved").count(),
        "rejected": reports.filter(status="Rejected").count(),
        "active_assignments": assignments.exclude(status__in=["DECLINED", "RESOLVED"]).count(),
    })


@extend_schema(
    tags=["Dashboards"],
    summary="Get Admin 2 assignment counts",
    responses=OpenApiTypes.OBJECT,
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin2_dashboard(request):
    if request.user.role != "ADMIN_2":
        return Response({"detail": "Only Admin 2 technicians can access this dashboard."}, status=status.HTTP_403_FORBIDDEN)
    assignments = Assignment.objects.filter(assigned_to=request.user)
    return Response({
        "total": assignments.count(),
        "assigned": assignments.filter(status="ASSIGNED").count(),
        "accepted": assignments.filter(status="ACCEPTED").count(),
        "in_progress": assignments.filter(status="IN_PROGRESS").count(),
        "blocked": assignments.filter(status="BLOCKED").count(),
        "resolved": assignments.filter(status="RESOLVED").count(),
    })
