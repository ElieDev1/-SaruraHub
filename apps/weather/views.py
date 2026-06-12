from django.shortcuts import render

from .models import Location, WeatherAlert
from .services import OpenWeatherService, get_recommendation_for


def weather_center(request):
    location_id = request.GET.get("location")
    locations = list(Location.objects.all())
    selected = None
    if location_id:
        selected = next((l for l in locations if str(l.id) == location_id), None)
    if not selected:
        selected = next((l for l in locations if l.is_default), None) or (
            locations[0] if locations else None
        )

    if selected:
        svc = OpenWeatherService()
        current = svc.current(float(selected.latitude), float(selected.longitude))
        forecast = svc.forecast_7day(float(selected.latitude), float(selected.longitude))
        recommendation = get_recommendation_for(current["condition"])
        alerts = WeatherAlert.objects.filter(
            location=selected, is_active=True
        ).order_by("-starts_at")[:5]
    else:
        current, forecast, recommendation, alerts = None, [], None, []

    return render(
        request,
        "weather/center.html",
        {
            "locations": locations,
            "selected": selected,
            "current": current,
            "forecast": forecast,
            "recommendation": recommendation,
            "alerts": alerts,
        },
    )
