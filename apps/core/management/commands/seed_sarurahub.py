"""Seed SaruraHub with realistic Rwanda-flavored sample data."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.marketplace.models import Category, Order, Product
from apps.subscriptions.models import Plan, Subscription
from apps.training.models import Article, CourseCategory
from apps.weather.models import FarmingRecommendation, Location, WeatherAlert

User = get_user_model()


class Command(BaseCommand):
    help = "Populate SaruraHub with sample data (idempotent)."

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Seeding SaruraHub..."))
        self._users()
        self._categories()
        self._products()
        self._training()
        self._weather()
        self._plans()
        self._orders()
        self.stdout.write(self.style.SUCCESS("Done."))

    def _users(self):
        users = [
            ("admin", "admin@sarurahub.rw", "admin", "Admin", "User", True, True),
            ("farmer1", "jean@sarurahub.rw", "farmer", "Jean", "Mukamana", False, False),
            ("farmer2", "alice@sarurahub.rw", "farmer", "Alice", "Uwase", False, False),
            ("trader1", "eric@sarurahub.rw", "trader", "Eric", "Habimana", False, False),
            ("trader2", "claudine@sarurahub.rw", "trader", "Claudine", "Ingabire", False, False),
            ("officer1", "patrick@sarurahub.rw", "extension_officer", "Patrick", "Nshimiyimana", False, False),
        ]
        for username, email, role, first, last, is_staff, is_super in users:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": email,
                    "first_name": first,
                    "last_name": last,
                    "role": role,
                    "is_staff": is_staff,
                    "is_superuser": is_super,
                    "is_verified": True,
                },
            )
            if created:
                user.set_password("password123")
                user.save()
                self.stdout.write(f"  + user {username}")

    def _categories(self):
        data = [
            ("Crops", "crops", "bi-flower2"),
            ("Livestock", "livestock", "bi-shop"),
            ("Dairy", "dairy", "bi-cup-straw"),
            ("Fruits", "fruits", "bi-apple"),
            ("Vegetables", "vegetables", "bi-basket3"),
            ("Poultry", "poultry", "bi-egg-fried"),
            ("Fish", "fish", "bi-water"),
        ]
        for name, kind, icon in data:
            Category.objects.get_or_create(name=name, defaults={"kind": kind, "icon": icon})

    def _products(self):
        farmer1 = User.objects.get(username="farmer1")
        farmer2 = User.objects.get(username="farmer2")
        cats = {c.name: c for c in Category.objects.all()}
        items = [
            (farmer1, "Vegetables", "Fresh Tomatoes (Kigali)", "Plump red tomatoes harvested this morning. Ideal for restaurants and retailers.", 800, "kg", 150, "Kigali", True, True),
            (farmer1, "Fruits", "Sweet Bananas — Musanze", "Sweet ripe bananas, grade A. Available year-round.", 500, "bunch", 80, "Musanze", False, True),
            (farmer2, "Dairy", "Fresh Cow Milk", "Pasteurized whole milk from grass-fed cows.", 600, "litre", 200, "Nyagatare", True, False),
            (farmer2, "Vegetables", "Cabbage Heads", "Crispy cabbages, perfect for wholesale.", 400, "piece", 500, "Musanze", False, False),
            (farmer1, "Crops", "Maize 50kg Bag", "Dry-yellow maize, harvested last month.", 25000, "bag", 40, "Kayonza", False, False),
            (farmer2, "Poultry", "Layer Eggs (tray)", "30-egg trays from healthy free-range hens.", 4500, "dozen", 60, "Kigali", False, True),
            (farmer1, "Livestock", "Friesian Calves", "3-month-old Friesian calves for sale.", 250000, "piece", 4, "Nyagatare", False, False),
            (farmer2, "Fruits", "Pineapples — Eastern Province", "Sweet juicy pineapples.", 1500, "piece", 100, "Bugesera", True, True),
        ]
        for farmer, cat, title, desc, price, unit, qty, district, organic, featured in items:
            Product.objects.get_or_create(
                title=title,
                defaults={
                    "farmer": farmer,
                    "category": cats[cat],
                    "description": desc,
                    "price": Decimal(price),
                    "unit": unit,
                    "quantity_available": Decimal(qty),
                    "min_order": Decimal("1"),
                    "location_district": district,
                    "is_organic": organic,
                    "is_featured": featured,
                },
            )

    def _training(self):
        cats_data = [
            ("Agronomy", "agriculture", "bi-flower2"),
            ("Livestock Care", "livestock", "bi-shop"),
            ("Agri-business", "business", "bi-cash-coin"),
            ("Climate-smart Farming", "technology", "bi-cloud-sun"),
        ]
        for name, kind, icon in cats_data:
            CourseCategory.objects.get_or_create(
                name=name, defaults={"kind": kind, "icon": icon}
            )
        author = User.objects.filter(role="extension_officer").first() or User.objects.first()
        articles = [
            ("Agronomy", "Improving Maize Yields in Rwanda", "Practical tips for boosting maize yields with proper spacing, fertilization, and pest control.", "article", "beginner"),
            ("Livestock Care", "Caring for Dairy Cows in the Dry Season", "Feeding, watering, and health management during the dry months.", "article", "intermediate"),
            ("Agri-business", "Selling on SaruraHub: A Farmer's Guide", "How to create irresistible product listings, set prices, and build trust with buyers.", "tutorial", "beginner"),
            ("Climate-smart Farming", "Reading the Weather: A Farmer's Toolkit", "Use the SaruraHub Weather Center to plan planting and harvesting.", "video", "beginner"),
        ]
        cat_lookup = {c.name: c for c in CourseCategory.objects.all()}
        for cat_name, title, summary, content_type, level in articles:
            Article.objects.get_or_create(
                title=title,
                defaults={
                    "category": cat_lookup[cat_name],
                    "author": author,
                    "summary": summary,
                    "content": summary + "\n\nFull content goes here. Edit in the admin panel.",
                    "content_type": content_type,
                    "level": level,
                    "is_published": True,
                    "is_featured": True,
                    "published_at": timezone.now(),
                    "duration_minutes": 8,
                },
            )

    def _weather(self):
        locations = [
            ("Kigali", "Kigali", -1.9536, 30.0606, True),
            ("Musanze", "Musanze", -1.4998, 29.6347, False),
            ("Nyagatare", "Nyagatare", -1.2978, 30.3257, False),
            ("Huye", "Huye", -2.5959, 29.7392, False),
        ]
        for name, district, lat, lon, default in locations:
            Location.objects.get_or_create(
                name=name,
                defaults={
                    "district": district,
                    "latitude": Decimal(str(lat)),
                    "longitude": Decimal(str(lon)),
                    "is_default": default,
                },
            )
        recs = [
            ("sunny", "Great day for field work", "Take advantage of clear skies for planting and harvesting. Stay hydrated.", "Apply mulching to retain soil moisture.", "Provide shade and plenty of water for livestock."),
            ("cloudy", "Mild conditions — keep watch", "Cool overcast days are ideal for transplanting seedlings.", "Inspect crops for signs of fungal disease.", "Normal grazing conditions; monitor for chill in valleys."),
            ("rainy", "Rainfall expected — plan accordingly", "Postpone spraying chemicals; protect harvested crops from moisture.", "Drain waterlogged fields. Avoid heavy machinery on wet soils.", "Move animals to dry shelter; check roof leaks."),
            ("stormy", "Severe weather warning", "Suspend outdoor activities and secure equipment.", "Stake or cover vulnerable crops.", "Bring all livestock indoors; reinforce shelter."),
            ("hot", "Heat stress risk", "Irrigate in the cool of the morning or evening.", "Mulch heavily; provide shade for sensitive crops.", "Increase water supply; provide shade for livestock."),
            ("cold", "Cool conditions", "Protect seedlings from cold nights with covers.", "Delay planting tropical crops.", "Provide extra bedding for animals."),
            ("dry", "Dry spell — conserve water", "Use drip irrigation if available; prioritize critical crops.", "Mulch and reduce tillage.", "Provide ample drinking water."),
            ("wet", "High humidity — fungal alert", "Watch for blight and mildew; ensure good airflow.", "Apply preventive bio-pesticides where appropriate.", "Keep livestock shelters well-ventilated."),
        ]
        for condition, title, advice, crops, livestock in recs:
            FarmingRecommendation.objects.get_or_create(
                condition=condition,
                defaults={
                    "title": title,
                    "advice": advice,
                    "crops_advice": crops,
                    "livestock_advice": livestock,
                    "icon": "bi-lightbulb",
                },
            )
        # Sample alert
        kigali = Location.objects.filter(name="Kigali").first()
        if kigali:
            WeatherAlert.objects.get_or_create(
                location=kigali,
                title="Heavy rainfall expected",
                defaults={
                    "description": "Heavy rains are forecast for the next 48 hours. Drain fields and protect harvested produce.",
                    "severity": WeatherAlert.Severity.WARNING,
                    "starts_at": timezone.now(),
                    "ends_at": timezone.now() + timedelta(days=2),
                    "is_active": True,
                },
            )

    def _plans(self):
        plans = [
            ("free", "Free", 0, 0, "Get started with the basics.", 3, False, False, False, False),
            ("basic", "Basic", 5000, 50000, "Best for active farmers and traders.", 25, True, False, False, False),
            ("premium", "Premium", 15000, 150000, "Unlock everything SaruraHub offers.", 250, True, True, True, True),
        ]
        for tier, name, monthly, yearly, desc, listings, feature, training, support, sms in plans:
            Plan.objects.get_or_create(
                tier=tier,
                defaults={
                    "name": name,
                    "price_monthly": Decimal(monthly),
                    "price_yearly": Decimal(yearly),
                    "description": desc,
                    "max_listings": listings,
                    "can_feature_listings": feature,
                    "can_access_premium_training": training,
                    "has_priority_support": support,
                    "has_weather_alerts_sms": sms,
                },
            )

    def _orders(self):
        trader = User.objects.filter(username="trader1").first()
        product = Product.objects.filter(title__icontains="Tomato").first()
        if trader and product:
            Order.objects.get_or_create(
                trader=trader,
                product=product,
                quantity=Decimal("50"),
                defaults={
                    "farmer": product.farmer,
                    "unit_price": product.price,
                    "delivery_address": "Nyabugogo Market",
                    "delivery_district": "Kigali",
                    "status": Order.Status.PENDING,
                },
            )
