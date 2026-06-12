from rest_framework import serializers

from .models import FarmingRecommendation, Location, WeatherAlert


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "district", "latitude", "longitude", "is_default"]


class WeatherAlertSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source="location.name", read_only=True)
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)

    class Meta:
        model = WeatherAlert
        fields = [
            "id",
            "location",
            "location_name",
            "title",
            "description",
            "severity",
            "severity_display",
            "starts_at",
            "ends_at",
            "is_active",
            "created_at",
        ]


class FarmingRecommendationSerializer(serializers.ModelSerializer):
    condition_display = serializers.CharField(source="get_condition_display", read_only=True)

    class Meta:
        model = FarmingRecommendation
        fields = [
            "id",
            "condition",
            "condition_display",
            "title",
            "advice",
            "crops_advice",
            "livestock_advice",
            "icon",
        ]
