
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('FixNow Information', {
            'fields': ('role', 'specialty', 'phone'),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('FixNow Information', {
            'fields': ('role', 'specialty', 'phone'),
        }),
    )

    list_display = (
        'username',
        'email',
        'role',
        'specialty',
        'is_active',
    )
