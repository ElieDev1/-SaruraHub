from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Plan, Subscription


def plans(request):
    return render(
        request,
        "subscriptions/plans.html",
        {"plans": Plan.objects.filter(is_active=True)},
    )


@login_required
def subscribe(request, tier):
    plan = get_object_or_404(Plan, tier=tier, is_active=True)
    sub, created = Subscription.objects.get_or_create(
        user=request.user,
        plan=plan,
        defaults={"status": Subscription.Status.ACTIVE},
    )
    if not created:
        sub.status = Subscription.Status.ACTIVE
        sub.save(update_fields=["status"])
    messages.success(
        request, f"You're now subscribed to the {plan.name} plan."
    )
    return redirect("subscriptions:my_subscription")


@login_required
def my_subscription(request):
    subs = Subscription.objects.select_related("plan").filter(user=request.user)
    return render(request, "subscriptions/my_subscription.html", {"subscriptions": subs})
