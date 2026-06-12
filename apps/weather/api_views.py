from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole

from .models import FarmingRecommendation, Location, WeatherAlert
from .serializers import (
    FarmingRecommendationSerializer,
    LocationSerializer,
    WeatherAlertSerializer,
)
from .services import OpenWeatherService, get_recommendation_for


class LocationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    permission_classes = [permissions.AllowAny]


class WeatherAlertViewSet(viewsets.ModelViewSet):
    queryset = WeatherAlert.objects.select_related("location")
    serializer_class = WeatherAlertSerializer
    filterset_fields = ["location", "severity", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsAdminRole()]


class FarmingRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FarmingRecommendation.objects.all()
    serializer_class = FarmingRecommendationSerializer
    permission_classes = [permissions.AllowAny]


class CurrentWeatherAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        lat = float(request.query_params.get("lat", -1.9536))
        lon = float(request.query_params.get("lon", 30.0606))
        svc = OpenWeatherService()
        data = svc.current(lat, lon)
        rec = get_recommendation_for(data["condition"])
        data["recommendation"] = (
            FarmingRecommendationSerializer(rec).data if rec else None
        )
        return Response(data)


class ForecastAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        lat = float(request.query_params.get("lat", -1.9536))
        lon = float(request.query_params.get("lon", 30.0606))
        svc = OpenWeatherService()
        forecast = svc.forecast_7day(lat, lon)
        return Response({"forecast": forecast})
