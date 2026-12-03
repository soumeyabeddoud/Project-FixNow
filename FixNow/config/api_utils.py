from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


def paginated_response(request, queryset, serializer_class, context=None):
    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = serializer_class(
        page,
        many=True,
        context=context or {},
    )
    return paginator.get_paginated_response(serializer.data)


def filter_by_created_date(queryset, query_params):
    date_filters = {}
    for parameter, lookup in (
        ("created_after", "created_at__date__gte"),
        ("created_before", "created_at__date__lte"),
    ):
        value = query_params.get(parameter)
        if not value:
            continue
        parsed_date = parse_date(value)
        if parsed_date is None:
            raise ValidationError({
                parameter: "Use a date in YYYY-MM-DD format.",
            })
        date_filters[lookup] = parsed_date

    start_date = date_filters.get("created_at__date__gte")
    end_date = date_filters.get("created_at__date__lte")
    if start_date and end_date and start_date > end_date:
        raise ValidationError({
            "created_before": "Must be on or after created_after.",
        })

    return queryset.filter(**date_filters)
