from rest_framework.permissions import BasePermission


class IsAdmin1(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "ADMIN_1"
        )


class IsAdmin2(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "ADMIN_2"
        )


class IsMaintenanceStaff(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None)
            in ["ADMIN_1", "ADMIN_2"]
        )