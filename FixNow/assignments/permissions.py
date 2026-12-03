from rest_framework.permissions import BasePermission


class IsAdmin1(BasePermission):
    message = "Only Admin 1 can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "ADMIN_1"
        )


class IsAdmin2(BasePermission):
    message = "Only Admin 2 technicians can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "ADMIN_2"
        )