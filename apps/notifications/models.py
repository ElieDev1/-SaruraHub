"""Persistent notifications for in-app delivery."""
from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Kind(models.TextChoices):
        ORDER = "order", "New / updated order"
        MESSAGE = "message", "New message"
        INQUIRY = "inquiry", "Product inquiry"
        WEATHER = "weather", "Weather alert"
        TRAINING = "training", "Training update"
        SYSTEM = "system", "System"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.SYSTEM)
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    link = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["recipient", "is_read"])]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title} ({self.recipient})"


def notify(recipient, kind, title, body="", link=""):
    """Helper to create a notification."""
    return Notification.objects.create(
        recipient=recipient, kind=kind, title=title, body=body, link=link
    )
