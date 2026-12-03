from rest_framework import serializers
from .models import FaultReport


MAX_PHOTO_BYTES = 10 * 1024 * 1024


class FaultReportSerializer(serializers.ModelSerializer):
    student_id = serializers.IntegerField(source="student.id", read_only=True)
    photo = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = FaultReport
        fields = [
            "id", "student_id", "title", "description", "category",
            "location", "photo", "priority", "status", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "student_id", "priority", "status", "created_at", "updated_at",
        ]

    def validate_photo(self, value):
        if value is not None and value.size > MAX_PHOTO_BYTES:
            raise serializers.ValidationError("Photo size must be 10 MB or smaller.")
        return value

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Title must be at least 3 characters.")
        return value

    def validate_description(self, value):
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError("Description must be at least 10 characters.")
        return value

    def validate(self, attrs):
        protected_fields = {"student_id", "priority", "status"}
        attempted_fields = protected_fields.intersection(self.initial_data)
        if attempted_fields:
            raise serializers.ValidationError({
                field: "This field cannot be set or changed through the report API."
                for field in attempted_fields
            })
        return attrs


class FaultReportCreateSerializer(FaultReportSerializer):
    class Meta(FaultReportSerializer.Meta):
        fields = [
            "id", "student_id", "title", "description", "category",
            "location", "photo", "priority", "status", "created_at", "updated_at",
        ]


class AdditionalInfoSerializer(serializers.Serializer):
    comment = serializers.CharField(min_length=3)


class PaginatedFaultReportSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = FaultReportSerializer(many=True)