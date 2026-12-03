from django.contrib import admin
from workflow.models import StatusHistory


@admin.register(StatusHistory)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "report",
        "old_status",
        "new_status",
        "changed_by",
        "created_at",
    )

    list_filter = (
        "old_status",
        "new_status",
        "created_at",
    )

    search_fields = (
        "report__title",
        "changed_by__email",
    )

    readonly_fields = (
        "created_at",
    )