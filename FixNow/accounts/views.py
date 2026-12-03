
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import CustomUser
from .serializers import (
    AccountsIndexSerializer,
    RegisterSerializer,
    RegistrationResponseSerializer,
    UserSerializer,
    ProfileUpdateSerializer,
    PasswordChangeSerializer,
    PasswordChangeResponseSerializer,
    AdminAccountCreateSerializer,
)


@extend_schema_view(
    post=extend_schema(
        tags=["Accounts"],
        summary="Obtain JWT tokens",
        description="Authenticates a user and returns an access/refresh token pair.",
    )
)
class LoginTokenView(TokenObtainPairView):
    pass


@extend_schema_view(
    post=extend_schema(
        tags=["Accounts"],
        summary="Refresh a JWT access token",
    )
)
class RefreshTokenView(TokenRefreshView):
    pass


class AccountsRootView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Accounts"],
        summary="List account endpoints",
        responses=AccountsIndexSerializer,
    )
    def get(self, request):
        return Response({
            "register": "/api/accounts/register/",
            "login": "/api/accounts/login/",
            "refresh": "/api/accounts/refresh/",
            "profile": "/api/accounts/profile/",
            "password_change": "/api/accounts/password/change/",
            "admin_account_create": "/api/accounts/admin/create/",
        })


class RegisterView(APIView):

    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Accounts"],
        summary="Register a student",
        description="Public registration always creates a STUDENT account; role fields are ignored.",
        request=RegisterSerializer,
        responses={201: RegistrationResponseSerializer},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                "message": "Student account created successfully!",
                "user": serializer.data
            },
            status=status.HTTP_201_CREATED
        )


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Accounts"],
        summary="Get the current profile",
        responses=UserSerializer,
    )
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    @extend_schema(
        tags=["Accounts"],
        summary="Update the current profile",
        request=ProfileUpdateSerializer,
        responses=UserSerializer,
    )
    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Accounts"],
        summary="Change the current password",
        request=PasswordChangeSerializer,
        responses=PasswordChangeResponseSerializer,
    )
    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        refresh = RefreshToken.for_user(request.user)
        return Response({
            "detail": "Password changed successfully.",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        })


class AdminAccountCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Accounts"],
        summary="Create an administrative account",
        description="Requires an authenticated ADMIN_1 account; only ADMIN_1 and ADMIN_2 roles are accepted.",
        request=AdminAccountCreateSerializer,
        responses={201: UserSerializer},
    )
    def post(self, request):
        if request.user.role != CustomUser.Role.ADMIN_1:
            return Response(
                {"detail": "Only Admin 1 can create administrative accounts."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = AdminAccountCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )
