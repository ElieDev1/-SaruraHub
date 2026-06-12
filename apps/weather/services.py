"""OpenWeatherMap integration with graceful fallback when API key is missing."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import requests
from django.conf import settings
from django.core.cache import cache

from .models import FarmingRecommendation

logger = logging.getLogger(__name__)

CACHE_TTL_CURRENT = 60 * 30  # 30 min
CACHE_TTL_FORECAST = 60 * 60 * 3  # 3 hours


@dataclass
class WeatherSnapshot:
    location: str
    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    description: str
    icon: str
    condition: str  # mapped to FarmingRecommendation.Condition


def _map_condition(temp: float, weather_main: str, humidity: int) -> str:
    main = (weather_main or "").lower()
    if "thunder" in main or "storm" in main:
        return FarmingRecommendation.Condition.STORMY
    if "rain" in main or "drizzle" in main:
        return FarmingRecommendation.Condition.RAINY
    if "cloud" in main:
        return FarmingRecommendation.Condition.CLOUDY
    if temp > 30:
        return FarmingRecommendation.Condition.HOT
    if temp < 15:
        return FarmingRecommendation.Condition.COLD
    if humidity > 80:
        return FarmingRecommendation.Condition.WET
    if humidity < 30:
        return FarmingRecommendation.Condition.DRY
    return FarmingRecommendation.Condition.SUNNY


class OpenWeatherService:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.OPENWEATHER_API_KEY
        self.base_url = settings.OPENWEATHER_BASE_URL

    def _get(self, path: str, params: dict[str, Any]) -> dict | None:
        if not self.api_key:
            logger.warning("OPENWEATHER_API_KEY not set — returning mock data.")
            return None
        params = {**params, "appid": self.api_key, "units": "metric"}
        try:
            resp = requests.get(f"{self.base_url}/{path}", params=params, timeout=8)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:
            logger.exception("OpenWeatherMap error: %s", exc)
            return None

    def current(self, lat: float, lon: float) -> dict:
        cache_key = f"weather:current:{lat:.3f}:{lon:.3f}"
        cached = cache.get(cache_key)
        if cached:
            return cached
        data = self._get("weather", {"lat": lat, "lon": lon}) or self._mock_current(lat, lon)
        result = self._parse_current(data)
        cache.set(cache_key, result, CACHE_TTL_CURRENT)
        return result

    def forecast_7day(self, lat: float, lon: float) -> list[dict]:
        cache_key = f"weather:forecast7:{lat:.3f}:{lon:.3f}"
        cached = cache.get(cache_key)
        if cached:
            return cached
        # Use the 5-day/3-hour forecast as a free-tier-friendly source, then group by day.
        data = self._get("forecast", {"lat": lat, "lon": lon})
        if not data:
            result = self._mock_forecast()
        else:
            result = self._aggregate_forecast(data)
        cache.set(cache_key, result, CACHE_TTL_FORECAST)
        return result

    def _parse_current(self, data: dict) -> dict:
        main = data.get("main", {})
        weather = (data.get("weather") or [{}])[0]
        wind = data.get("wind", {})
        temp = float(main.get("temp", 0))
        humidity = int(main.get("humidity", 0))
        condition = _map_condition(temp, weather.get("main", ""), humidity)
        return {
            "location": data.get("name", "Unknown"),
            "temperature": temp,
            "feels_like": float(main.get("feels_like", temp)),
            "humidity": humidity,
            "wind_speed": float(wind.get("speed", 0)),
            "description": weather.get("description", "").title(),
            "icon": weather.get("icon", ""),
            "condition": condition,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def _aggregate_forecast(self, data: dict) -> list[dict]:
        days: dict[str, dict] = {}
        for entry in data.get("list", []):
            date_str = entry.get("dt_txt", "").split(" ")[0]
            if not date_str:
                continue
            main = entry.get("main", {})
            weather = (entry.get("weather") or [{}])[0]
            day = days.setdefault(
                date_str,
                {
                    "date": date_str,
                    "temp_min": float("inf"),
                    "temp_max": float("-inf"),
                    "humidity": [],
                    "descriptions": [],
                    "icons": [],
                },
            )
            day["temp_min"] = min(day["temp_min"], float(main.get("temp_min", 0)))
            day["temp_max"] = max(day["temp_max"], float(main.get("temp_max", 0)))
            day["humidity"].append(int(main.get("humidity", 0)))
            day["descriptions"].append(weather.get("description", ""))
            day["icons"].append(weather.get("icon", ""))

        result = []
        for d in list(days.values())[:7]:
            avg_humidity = (
                sum(d["humidity"]) // len(d["humidity"]) if d["humidity"] else 0
            )
            # pick most frequent description/icon
            desc = max(set(d["descriptions"]), key=d["descriptions"].count) if d["descriptions"] else ""
            icon = max(set(d["icons"]), key=d["icons"].count) if d["icons"] else ""
            avg_temp = (d["temp_min"] + d["temp_max"]) / 2
            result.append(
                {
                    "date": d["date"],
                    "temp_min": round(d["temp_min"], 1),
                    "temp_max": round(d["temp_max"], 1),
                    "humidity": avg_humidity,
                    "description": desc.title(),
                    "icon": icon,
                    "condition": _map_condition(avg_temp, desc, avg_humidity),
                }
            )
        return result

    @staticmethod
    def _mock_current(lat: float, lon: float) -> dict:
        return {
            "name": "Kigali",
            "main": {"temp": 22.0, "feels_like": 22.0, "humidity": 65},
            "weather": [{"main": "Clouds", "description": "scattered clouds", "icon": "03d"}],
            "wind": {"speed": 2.5},
        }

    @staticmethod
    def _mock_forecast() -> list[dict]:
        from datetime import date, timedelta

        out = []
        today = date.today()
        for i in range(7):
            d = today + timedelta(days=i)
            out.append(
                {
                    "date": d.isoformat(),
                    "temp_min": 16.0 + (i % 3),
                    "temp_max": 26.0 + (i % 2),
                    "humidity": 60 + i,
                    "description": "Partly Cloudy",
                    "icon": "02d",
                    "condition": FarmingRecommendation.Condition.CLOUDY,
                }
            )
        return out


def get_recommendation_for(condition: str) -> FarmingRecommendation | None:
    try:
        return FarmingRecommendation.objects.get(condition=condition)
    except FarmingRecommendation.DoesNotExist:
        return None
