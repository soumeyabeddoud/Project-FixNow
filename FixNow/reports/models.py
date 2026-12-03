
from django.conf import settings
from django.db import models


class FaultReport(models.Model):
    CATEGORY_CHOICES = [
        ("water", "Water"),
        ("electricity", "Electricity"),
        ("carpentry", "Carpentry"),
        ("elevator", "Elevator"),
        ("other", "Other"),
    ]

    STATUS_CHOICES = [
        ("Submitted", "Submitted"),
        ("Verified", "Verified"),
        ("Forwarded", "Forwarded"),
        ("Assigned", "Assigned"),
        ("Needs More Info", "Needs More Info"),
        ("In Progress", "In Progress"),
        ("Resolved", "Resolved"),
        ("Rejected", "Rejected"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="fault_reports",
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default="other",
    )
    location = models.CharField(max_length=255)
    photo = models.ImageField(
        upload_to="reports/",
        blank=True,
        null=True,
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="Submitted",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    PRIORITY_CHOICES = [
    ("LOW", "Low"),
    ("MEDIUM", "Medium"),
    ("HIGH", "High"),
    ("URGENT", "Urgent"),
]

    priority = models.CharField(
    max_length=10,
    choices=PRIORITY_CHOICES,
    blank=True,
    default=""
)
    def __str__(self):
        return f"{self.title} - {self.status}"
