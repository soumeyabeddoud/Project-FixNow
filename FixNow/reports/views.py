
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import FaultReport
from .serializers import FaultReportSerializer
from .permissions import can_create_report, can_view_report


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def reports_list_create(request):

    if request.method == "GET":
        role = getattr(request.user, "role", None)

        reports = FaultReport.objects.all().order_by("-created_at")

        if role == "STUDENT":
            reports = reports.filter(student=request.user)

        elif role not in ["ADMIN_1", "ADMIN_2"]:
            return Response(
                {"error": "Permission denied."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = FaultReportSerializer(reports, many=True)

        return Response({
            "count": reports.count(),
            "results": serializer.data,
        })

    if not can_create_report(request.user):
        return Response(
            {"error": "Only students can create reports."},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = FaultReportSerializer(
    data=request.data,
    context={"request": request},
)

    if serializer.is_valid():
        report = serializer.save(student=request.user)

        return Response(
            {
                "message": "Report created successfully.",
                "report": FaultReportSerializer(report).data,
            },
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )



@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def report_detail(request, report_id):

    report = get_object_or_404(FaultReport, pk=report_id)

    # Only ADMIN_2 can update priority.
    if request.method == "PATCH":

        if getattr(request.user, "role", None) != "ADMIN_2":
            return Response(
                {"error": "Only ADMIN_2 can update priority."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # ADMIN_2 can update priority only.
        if set(request.data.keys()) != {"priority"}:
            return Response(
                {"error": "You can only update priority."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = FaultReportSerializer(
            report,
            data=request.data,
            partial=True,
            context={"request": request},
        )

        if serializer.is_valid():
            report = serializer.save()

            return Response({
                "message": "Priority updated successfully.",
                "report": serializer.data,
            })

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    # GET: Check who can view the report.
    if not can_view_report(request.user, report):
        return Response(
            {"error": "You cannot view this report."},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = FaultReportSerializer(report)

    return Response({"report": serializer.data})
