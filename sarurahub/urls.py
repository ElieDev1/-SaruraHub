"""SaruraHub URL configuration."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

api_v1_patterns = [
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/token/verify/", TokenVerifyView.as_view(), name="token_verify"),
    path("accounts/", include("apps.accounts.api_urls")),
    path("marketplace/", include("apps.marketplace.api_urls")),
    path("training/", include("apps.training.api_urls")),
    path("weather/", include("apps.weather.api_urls")),
    path("messaging/", include("apps.messaging.api_urls")),
    path("notifications/", include("apps.notifications.api_urls")),
    path("subscriptions/", include("apps.subscriptions.api_urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    # API
    path("api/v1/", include(api_v1_patterns)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    # Web
    path("accounts/", include("apps.accounts.urls")),
    path("marketplace/", include("apps.marketplace.urls")),
    path("training/", include("apps.training.urls")),
    path("weather/", include("apps.weather.urls")),
    path("messaging/", include("apps.messaging.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("subscriptions/", include("apps.subscriptions.urls")),
    path("", include("apps.core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
