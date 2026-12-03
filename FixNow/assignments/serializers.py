from rest_framework import serializers

from accounts.models import CustomUser
from reports.models import FaultReport
from assignments.models import Assignment
from workflow.models import StatusHistory


class TechnicianSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "first_name", "last_name", "email", "specialty"]


class ReportForAdminSerializer(serializers.ModelSerializer):
    student_email = serializers.EmailField(
        source="student.email",
        read_only=True
    )

    class Meta:
        model = FaultReport
        fields = [
            "id",
            "student",
            "student_email",
            "title",
            "description",
            "category",
            "location",
            "photo",
            "status",
            "priority",
            "created_at",
            "updated_at",
        ]


class AssignmentSerializer(serializers.ModelSerializer):
    technician = TechnicianSerializer(
        source="assigned_to",
        read_only=True
    )

    report_title = serializers.CharField(
        source="report.title",
        read_only=True
    )

    class Meta:
        model = Assignment
        fields = [
            "id",
            "report",
            "report_title",
            "assigned_to",
            "technician",
            "assigned_by",
            "status",
            "estimated_date",
            "estimated_duration_minutes",
            "comment",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "assigned_to",
            "assigned_by",
            "status",
            "created_at",
            "updated_at",
        ]


class AssignReportSerializer(serializers.Serializer):
    technician_id = serializers.IntegerField()
    priority = serializers.ChoiceField(
        choices=["LOW", "MEDIUM", "HIGH", "URGENT"]
    )
    comment = serializers.CharField(
        required=False,
        allow_blank=True
    )

    def validate_technician_id(self, value):
        try:
            technician = CustomUser.objects.get(pk=value)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError(
                "Technician does not exist."
            )

        if technician.role != "ADMIN_2":
            raise serializers.ValidationError(
                "User must have the ADMIN_2 role."
            )

        if not technician.is_active:
            raise serializers.ValidationError(
                "Technician account is inactive."
            )

        return value


class AssignmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            Assignment.Status.ACCEPTED,
            Assignment.Status.DECLINED,
            Assignment.Status.IN_PROGRESS,
            Assignment.Status.BLOCKED,
            Assignment.Status.RESOLVED,
        ]
    )

    comment = serializers.CharField(
        required=False,
        allow_blank=True
    )

    def validate(self, attrs):
        if (
            attrs["status"] in [
                Assignment.Status.DECLINED,
                Assignment.Status.BLOCKED,
            ]
            and not attrs.get("comment", "").strip()
        ):
            raise serializers.ValidationError({
                "comment": "A comment is required when declining or blocking an assignment.",
            })
        return attrs


class ScheduleSerializer(serializers.Serializer):
    estimated_date = serializers.DateTimeField(required=True)

    estimated_duration_minutes = serializers.IntegerField(
        required=True,
        min_value=1
    )

    comment = serializers.CharField(
        required=False,
        allow_blank=True
    )


class PrioritySerializer(serializers.Serializer):
    priority = serializers.ChoiceField(
        choices=["LOW", "MEDIUM", "HIGH", "URGENT"]
    )


class ReportCommentSerializer(serializers.Serializer):
    comment = serializers.CharField(
        required=False,
        allow_blank=True
    )


class AssignmentStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_email = serializers.EmailField(
        source="changed_by.email",
        read_only=True
    )

    class Meta:
        model = StatusHistory
        fields = [
            "id",
            "report",
            "old_status",
            "new_status",
            "changed_by",
            "changed_by_email",
            "comment",
            "created_at",
        ]


class PaginatedTechnicianSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = TechnicianSerializer(many=True)


class PaginatedReportForAdminSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = ReportForAdminSerializer(many=True)


class PaginatedAssignmentSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = AssignmentSerializer(many=True)


class PaginatedAssignmentHistorySerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = AssignmentStatusHistorySerializer(many=True)