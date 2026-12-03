
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password as django_validate_password
from django.core.exceptions import ValidationError
from .models import CustomUser


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    email = serializers.EmailField(required=True)

    class Meta:
        model = CustomUser
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'password'
        ]

    def validate_password(self, value):
        try:
            django_validate_password(value)
        except ValidationError as error:
            raise serializers.ValidationError(error.messages)

        return value

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            email=validated_data['email'],
            password=validated_data['password'],
            role=CustomUser.Role.STUDENT,
            specialty="",
        )

        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            "id", "username", "first_name", "last_name", "email",
            "phone", "role", "specialty", "is_active",
        ]
        read_only_fields = ["id", "username", "role", "specialty", "is_active"]


class RegistrationUserResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "username", "first_name", "last_name", "email"]


class RegistrationResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    user = RegistrationUserResponseSerializer()


class AccountsIndexSerializer(serializers.Serializer):
    register = serializers.CharField()
    login = serializers.CharField()
    refresh = serializers.CharField()
    profile = serializers.CharField()
    password_change = serializers.CharField()
    admin_account_create = serializers.CharField()


class PasswordChangeResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    access = serializers.CharField()
    refresh = serializers.CharField()


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "email", "phone"]

    def validate_email(self, value):
        user = self.context["request"].user
        if CustomUser.objects.exclude(pk=user.pk).filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value

    def validate_new_password(self, value):
        try:
            django_validate_password(value, self.context["request"].user)
        except ValidationError as error:
            raise serializers.ValidationError(error.messages)
        return value


class AdminAccountCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = [
            "id", "username", "first_name", "last_name", "email",
            "password", "role", "specialty",
        ]

    def validate_role(self, value):
        if value not in [CustomUser.Role.ADMIN_1, CustomUser.Role.ADMIN_2]:
            raise serializers.ValidationError("Only ADMIN_1 or ADMIN_2 accounts can be created here.")
        return value

    def validate_password(self, value):
        try:
            django_validate_password(value)
        except ValidationError as error:
            raise serializers.ValidationError(error.messages)
        return value

    def validate(self, attrs):
        attrs["specialty"] = attrs.get("specialty") or ""
        if attrs["role"] == CustomUser.Role.ADMIN_2 and not attrs["specialty"]:
            raise serializers.ValidationError({"specialty": "Admin 2 must have a specialty."})
        if attrs["role"] != CustomUser.Role.ADMIN_2 and attrs["specialty"]:
            raise serializers.ValidationError({"specialty": "Only Admin 2 can have a specialty."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        return CustomUser.objects.create_user(password=password, **validated_data)
