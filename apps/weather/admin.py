from django.contrib import admin

from .models import FarmingRecommendation, Location, WeatherAlert


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "latitude", "longitude", "is_default")
    list_filter = ("district", "is_default")
    search_fields = ("name", "district")


@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "severity", "starts_at", "ends_at", "is_active")
    list_filter = ("severity", "is_active", "location")
    search_fields = ("title", "description")


@admin.register(FarmingRecommendation)
class FarmingRecommendationAdmin(admin.ModelAdmin):
    list_display = ("condition", "title")
    search_fields = ("title", "advice")
