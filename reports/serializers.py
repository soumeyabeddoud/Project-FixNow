
from rest_framework import serializers
from .models import FaultReport


class FaultReportSerializer(serializers.ModelSerializer):
    student_id = serializers.IntegerField(
        source="student.id",
        read_only=True
    )

    class Meta:
        model = FaultReport
        fields = [
            "id",
            "student_id",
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
        read_only_fields = [
            "id",
            "student_id",
            "status",
            "created_at",
            "updated_at",
        ]

    def get_fields(self):
        fields = super().get_fields()

        request = self.context.get("request")

        # Only ADMIN_2 can set or change priority.
        if not request or getattr(request.user, "role", None) != "ADMIN_2":
            fields["priority"].read_only = True

        return fields
