from django.conf import settings
from django.db import models


class Assignment(models.Model):

    class Status(models.TextChoices):
        ASSIGNED = "ASSIGNED", "Assigned"
        ACCEPTED = "ACCEPTED", "Accepted"
        DECLINED = "DECLINED", "Declined"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        BLOCKED = "BLOCKED", "Blocked"
        RESOLVED = "RESOLVED", "Resolved"

    report = models.ForeignKey(
        "reports.FaultReport",
        on_delete=models.CASCADE,
        related_name="assignments"
    )

    # Nullable حالياً لمطابقة migration المطبقة.
    # Service تمنع إنشاء Assignment بدون تقني.
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assignments_received",
        null=True,
        blank=True
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assignments_given"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ASSIGNED
    )

    estimated_date = models.DateTimeField(
        null=True,
        blank=True
    )

    estimated_duration_minutes = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    comment = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"Assignment #{self.pk} - "
            f"Report #{self.report_id}"
        )