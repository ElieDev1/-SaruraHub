from django.urls import path
from rest_framework.routers import DefaultRouter

from .api_views import (
    CurrentWeatherAPIView,
    FarmingRecommendationViewSet,
    ForecastAPIView,
    LocationViewSet,
    WeatherAlertViewSet,
)

router = DefaultRouter()
router.register("locations", LocationViewSet, basename="location")
router.register("alerts", WeatherAlertViewSet, basename="weather_alert")
router.register("recommendations", FarmingRecommendationViewSet, basename="recommendation")

urlpatterns = router.urls + [
    path("current/", CurrentWeatherAPIView.as_view(), name="current"),
    path("forecast/", ForecastAPIView.as_view(), name="forecast"),
]
