"""Custom user model with role-based access."""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class UserRole(models.TextChoices):
    ADMIN = "admin", _("Administrator")
    FARMER = "farmer", _("Farmer")
    TRADER = "trader", _("Trader")
    EXTENSION_OFFICER = "extension_officer", _("Extension Officer")


class User(AbstractUser):
    """Custom user keyed by email with a role."""

    email = models.EmailField(_("email address"), unique=True)
    role = models.CharField(
        max_length=32,
        choices=UserRole.choices,
        default=UserRole.FARMER,
    )
    phone_number = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_farmer(self):
        return self.role == UserRole.FARMER

    @property
    def is_trader(self):
        return self.role == UserRole.TRADER

    @property
    def is_extension_officer(self):
        return self.role == UserRole.EXTENSION_OFFICER

    @property
    def is_admin_role(self):
        return self.role == UserRole.ADMIN or self.is_superuser

    def get_absolute_url(self):
        return reverse("accounts:profile", kwargs={"username": self.username})


class Profile(models.Model):
    """Extended profile information for a user."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.TextField(blank=True)
    district = models.CharField(max_length=64, blank=True)
    sector = models.CharField(max_length=64, blank=True)
    cell = models.CharField(max_length=64, blank=True)
    address = models.CharField(max_length=255, blank=True)
    farm_size_hectares = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True
    )
    business_name = models.CharField(max_length=255, blank=True)
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user}"
