"""Auto-create notifications on relevant events."""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import NoReverseMatch, reverse

from apps.marketplace.models import Inquiry, Order
from apps.messaging.models import Message
from apps.training.models import Article
from apps.weather.models import WeatherAlert

from .models import Notification, notify


def _safe_reverse(name, **kwargs):
    try:
        return reverse(name, kwargs=kwargs)
    except NoReverseMatch:
        return ""


@receiver(post_save, sender=Order)
def on_order_save(sender, instance, created, **kwargs):
    link = _safe_reverse("marketplace:order_detail", reference=instance.reference)
    if created:
        notify(
            instance.farmer,
            Notification.Kind.ORDER,
            "New order received",
            body=f"{instance.trader.get_full_name() or instance.trader.username} ordered {instance.quantity} {instance.product.unit} of {instance.product.title}.",
            link=link,
        )
    else:
        notify(
            instance.trader,
            Notification.Kind.ORDER,
            f"Order {instance.reference} — {instance.get_status_display()}",
            body=f"Your order for {instance.product.title} is now {instance.get_status_display().lower()}.",
            link=link,
        )


@receiver(post_save, sender=Inquiry)
def on_inquiry_created(sender, instance, created, **kwargs):
    if created:
        notify(
            instance.product.farmer,
            Notification.Kind.INQUIRY,
            "New product inquiry",
            body=f"{instance.trader.get_full_name() or instance.trader.username} asked about {instance.product.title}.",
            link=_safe_reverse("marketplace:product_detail", slug=instance.product.slug),
        )


@receiver(post_save, sender=Message)
def on_message_sent(sender, instance, created, **kwargs):
    if created:
        for participant in instance.conversation.participants.exclude(pk=instance.sender.pk):
            notify(
                participant,
                Notification.Kind.MESSAGE,
                f"New message from {instance.sender.get_full_name() or instance.sender.username}",
                body=instance.body[:140],
                link=_safe_reverse("messaging:conversation", pk=instance.conversation.pk),
            )


@receiver(post_save, sender=WeatherAlert)
def on_weather_alert(sender, instance, created, **kwargs):
    if created and instance.is_active:
        # Notify users whose profile district matches the location district.
        from apps.accounts.models import User

        if instance.location.district:
            users = User.objects.filter(profile__district__iexact=instance.location.district)
            for u in users:
                notify(
                    u,
                    Notification.Kind.WEATHER,
                    f"Weather {instance.get_severity_display()}: {instance.title}",
                    body=instance.description[:200],
                )


@receiver(post_save, sender=Article)
def on_article_published(sender, instance, created, **kwargs):
    if instance.is_published and instance.published_at is None:
        return
    # Only notify on transition to published (best-effort): notify all extension officers + farmers on first publish.
    if not created and instance.is_published:
        from apps.accounts.models import User, UserRole

        users = User.objects.filter(
            role__in=[UserRole.FARMER, UserRole.EXTENSION_OFFICER]
        )
        # Avoid spamming: only send if no notification for this article exists yet.
        existing = Notification.objects.filter(
            kind=Notification.Kind.TRAINING,
            title__icontains=instance.title,
        ).exists()
        if existing:
            return
        for u in users:
            notify(
                u,
                Notification.Kind.TRAINING,
                f"New training: {instance.title}",
                body=instance.summary[:200],
                link=_safe_reverse("training:article_detail", slug=instance.slug),
            )
