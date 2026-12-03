from django.db.models import QuerySet, Q
from rest_framework.exceptions import ValidationError

from config.api_utils import filter_by_created_date
from .models import FaultReport


def filter_fault_reports(queryset: QuerySet, query_params) -> QuerySet:
    choice_filters = (
        ("status", FaultReport.STATUS_CHOICES),
        ("category", FaultReport.CATEGORY_CHOICES),
        ("priority", FaultReport.PRIORITY_CHOICES),
    )

    for parameter, choices in choice_filters:
        value = query_params.get(parameter)
        if not value:
            continue
        allowed_values = {choice[0] for choice in choices}
        if value not in allowed_values:
            raise ValidationError({
                parameter: "Invalid filter value.",
            })
        queryset = queryset.filter(**{parameter: value})

    search = query_params.get("search", "").strip()
    if search:
        queryset = queryset.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(location__icontains=search)
        )

    return filter_by_created_date(queryset, query_params)
