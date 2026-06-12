from django.urls import path

from . import views

app_name = "subscriptions"

urlpatterns = [
    path("", views.plans, name="plans"),
    path("me/", views.my_subscription, name="my_subscription"),
    path("subscribe/<str:tier>/", views.subscribe, name="subscribe"),
]
