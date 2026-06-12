from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import render

from apps.marketplace.models import Category, Order, Product
from apps.training.models import Article
from apps.weather.models import Location
from apps.weather.services import OpenWeatherService, get_recommendation_for

User = get_user_model()


def home(request):
    featured_products = Product.objects.filter(is_featured=True).select_related(
        "category", "farmer"
    )[:6]
    latest_products = Product.objects.select_related("category", "farmer")[:8]
    categories = Category.objects.filter(is_active=True)[:8]
    featured_articles = Article.objects.filter(is_published=True, is_featured=True)[:3]

    default_location = Location.objects.filter(is_default=True).first() or Location.objects.first()
    current_weather = None
    if default_location:
        svc = OpenWeatherService()
        current_weather = svc.current(
            float(default_location.latitude), float(default_location.longitude)
        )

    return render(
        request,
        "core/home.html",
        {
            "featured_products": featured_products,
            "latest_products": latest_products,
            "categories": categories,
            "featured_articles": featured_articles,
            "current_weather": current_weather,
            "default_location": default_location,
        },
    )


@login_required
def dashboard(request):
    user = request.user
    if user.is_admin_role or user.is_staff:
        return _admin_dashboard(request)
    if user.is_farmer:
        return _farmer_dashboard(request)
    if user.is_trader:
        return _trader_dashboard(request)
    if user.is_extension_officer:
        return _extension_officer_dashboard(request)
    return render(request, "core/dashboard_generic.html")


def _farmer_dashboard(request):
    user = request.user
    products = Product.objects.filter(farmer=user)
    orders = Order.objects.filter(farmer=user).select_related("product", "trader")
    stats = {
        "products": products.count(),
        "orders_total": orders.count(),
        "orders_pending": orders.filter(status=Order.Status.PENDING).count(),
        "revenue": orders.filter(
            status__in=[Order.Status.CONFIRMED, Order.Status.DELIVERED]
        ).aggregate(total=Sum("total_price"))["total"]
        or 0,
    }
    return render(
        request,
        "core/dashboard_farmer.html",
        {
            "stats": stats,
            "recent_products": products[:5],
            "recent_orders": orders[:10],
        },
    )


def _trader_dashboard(request):
    user = request.user
    orders = Order.objects.filter(trader=user).select_related("product", "farmer")
    stats = {
        "orders_total": orders.count(),
        "orders_pending": orders.filter(status=Order.Status.PENDING).count(),
        "orders_delivered": orders.filter(status=Order.Status.DELIVERED).count(),
        "spend": orders.filter(
            status__in=[Order.Status.CONFIRMED, Order.Status.DELIVERED]
        ).aggregate(total=Sum("total_price"))["total"]
        or 0,
    }
    recommended = Product.objects.filter(is_featured=True).select_related("category")[:6]
    return render(
        request,
        "core/dashboard_trader.html",
        {
            "stats": stats,
            "recent_orders": orders[:10],
            "recommended": recommended,
        },
    )


def _admin_dashboard(request):
    stats = {
        "users": User.objects.count(),
        "farmers": User.objects.filter(role="farmer").count(),
        "traders": User.objects.filter(role="trader").count(),
        "products": Product.objects.count(),
        "orders": Order.objects.count(),
        "articles": Article.objects.count(),
    }
    top_categories = (
        Category.objects.annotate(num=Count("products")).order_by("-num")[:5]
    )
    recent_orders = Order.objects.select_related("product", "trader", "farmer")[:10]
    return render(
        request,
        "core/dashboard_admin.html",
        {
            "stats": stats,
            "top_categories": top_categories,
            "recent_orders": recent_orders,
        },
    )


def _extension_officer_dashboard(request):
    return render(
        request,
        "core/dashboard_extension_officer.html",
        {
            "recent_articles": Article.objects.filter(is_published=True)[:8],
            "farmers": User.objects.filter(role="farmer")[:10],
        },
    )


def about(request):
    return render(request, "core/about.html")


def contact(request):
    return render(request, "core/contact.html")
