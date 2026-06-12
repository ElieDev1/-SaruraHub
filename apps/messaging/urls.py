from django.urls import path

from . import views

app_name = "messaging"

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("start/<int:user_id>/", views.start_conversation, name="start_conversation"),
    path("<int:pk>/", views.conversation_view, name="conversation"),
]
