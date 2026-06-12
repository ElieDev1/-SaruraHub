"""Weather Center: locations, cached forecasts, alerts, recommendations."""
from django.conf import settings
from django.db import models


class Location(models.Model):
    name = models.CharField(max_length=120, unique=True)
    district = models.CharField(max_length=64, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class WeatherAlert(models.Model):
    class Severity(models.TextChoices):
        INFO = "info", "Information"
        ADVISORY = "advisory", "Advisory"
        WARNING = "warning", "Warning"
        SEVERE = "severe", "Severe"

    location = models.ForeignKey(
        Location, on_delete=models.CASCADE, related_name="alerts"
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(
        max_length=16, choices=Severity.choices, default=Severity.INFO
    )
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="weather_alerts",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-starts_at"]

    def __str__(self):
        return f"{self.get_severity_display()}: {self.title}"


class FarmingRecommendation(models.Model):
    """Maps weather conditions to farming advice."""

    class Condition(models.TextChoices):
        SUNNY = "sunny", "Sunny / Clear"
        CLOUDY = "cloudy", "Cloudy"
        RAINY = "rainy", "Rainy"
        STORMY = "stormy", "Stormy"
        HOT = "hot", "Hot (>30°C)"
        COLD = "cold", "Cold (<15°C)"
        DRY = "dry", "Dry"
        WET = "wet", "Wet / High humidity"

    condition = models.CharField(max_length=20, choices=Condition.choices, unique=True)
    title = models.CharField(max_length=200)
    advice = models.TextField()
    crops_advice = models.TextField(blank=True)
    livestock_advice = models.TextField(blank=True)
    icon = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ["condition"]

    def __str__(self):
        return f"{self.get_condition_display()} — {self.title}"
