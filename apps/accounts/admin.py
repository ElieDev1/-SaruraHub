from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Profile, User


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "is_verified",
        "is_active",
        "date_joined",
    )
    list_filter = ("role", "is_verified", "is_active", "is_staff", "date_joined")
    search_fields = ("username", "email", "first_name", "last_name", "phone_number")
    ordering = ("-date_joined",)
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "SaruraHub",
            {
                "fields": ("role", "phone_number", "avatar", "is_verified"),
            },
        ),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("SaruraHub", {"fields": ("email", "role", "phone_number")}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "district", "sector", "business_name", "updated_at")
    search_fields = ("user__username", "user__email", "district", "business_name")
    list_filter = ("district",)
