from django.contrib import admin
from assignments.models import Assignment


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "report",
        "assigned_to",
        "assigned_by",
        "status",
        "estimated_date",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "report__title",
        "assigned_to__email",
        "assigned_by__email",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )