
from django.contrib import admin
from .models import FaultReport


# @admin.register(FaultReport)
# class FaultReportAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "title",
#         "student",
#         "category",
#         "status",
#         "created_at",
#     )
#     list_filter = ("category", "status", "created_at")
#     search_fields = (
#         "title",
#         "description",
#         "location",
#     )
#     readonly_fields = ("created_at", "updated_at")


from django.contrib import admin
from .models import FaultReport


@admin.register(FaultReport)
class FaultReportAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "student",
        "category",
        "location",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "category",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "location",
        "student__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )
