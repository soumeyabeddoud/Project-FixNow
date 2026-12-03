from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers
from drf_spectacular.utils import extend_schema, extend_schema_view
from drf_spectacular.views import SpectacularAPIView


class ApiRootSerializer(serializers.Serializer):
    reports = serializers.CharField()
    workflow = serializers.CharField()
    assignments = serializers.CharField()
    accounts = serializers.CharField()
    schema = serializers.CharField()
    documentation = serializers.CharField()


class ApiRootView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["API"],
        summary="List API sections",
        description="Returns links to the API namespaces and OpenAPI documentation.",
        responses=ApiRootSerializer,
    )
    def get(self, request):
        return Response({
            "reports": "/api/reports/",
            "workflow": "/api/workflow/",
            "assignments": "/api/assignments/",
            "accounts": "/api/accounts/",
            "schema": "/api/schema/",
            "documentation": "/api/docs/",
        })


@extend_schema_view(
    get=extend_schema(
        tags=["API"],
        summary="Download the OpenAPI schema",
        description="Returns the generated OpenAPI 3 schema for the FixNow API.",
    )
)
class ApiSchemaView(SpectacularAPIView):
    pass
