
from rest_framework import serializers
from .models import StatusHistory
from reports.models import FaultReport


class StatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = StatusHistory
        fields = [
            "id",
            "report",
            "old_status",
            "new_status",
            "changed_by",
            "changed_by_name",
            "comment",
            "created_at",
        ]
        read_only_fields = fields

    def get_changed_by_name(self, obj) -> str | None:
        if obj.changed_by:
            return obj.changed_by.get_username()
        return None


class ReportStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=FaultReport.STATUS_CHOICES)
    comment = serializers.CharField(required=False, allow_blank=True)


class PaginatedStatusHistorySerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = StatusHistorySerializer(many=True)
