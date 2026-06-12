from django.urls import path

from . import api_views

app_name = "accounts_api"

urlpatterns = [
    path("register/", api_views.RegisterAPIView.as_view(), name="register"),
    path("me/", api_views.MeAPIView.as_view(), name="me"),
    path("profile/", api_views.ProfileAPIView.as_view(), name="profile"),
    path("users/", api_views.UserListAPIView.as_view(), name="users"),
]
