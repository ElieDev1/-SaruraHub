"""Marketplace: products, categories, orders, inquiries."""
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    class Kind(models.TextChoices):
        CROPS = "crops", "Crops"
        LIVESTOCK = "livestock", "Livestock"
        DAIRY = "dairy", "Dairy"
        FRUITS = "fruits", "Fruits"
        VEGETABLES = "vegetables", "Vegetables"
        POULTRY = "poultry", "Poultry"
        FISH = "fish", "Fish"
        OTHER = "other", "Other"

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.OTHER)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=64, blank=True, help_text="Bootstrap icon class")
    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE, related_name="children"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("marketplace:category", kwargs={"slug": self.slug})


class Product(models.Model):
    class Availability(models.TextChoices):
        AVAILABLE = "available", "Available"
        LIMITED = "limited", "Limited Stock"
        OUT_OF_STOCK = "out_of_stock", "Out of Stock"
        PRE_ORDER = "pre_order", "Pre-order"

    class Unit(models.TextChoices):
        KG = "kg", "Kilogram"
        TON = "ton", "Ton"
        LITRE = "litre", "Litre"
        DOZEN = "dozen", "Dozen"
        PIECE = "piece", "Piece"
        BAG = "bag", "Bag"
        BUNCH = "bunch", "Bunch"

    farmer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="products",
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    unit = models.CharField(max_length=16, choices=Unit.choices, default=Unit.KG)
    quantity_available = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    min_order = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("1.00")
    )
    availability = models.CharField(
        max_length=20, choices=Availability.choices, default=Availability.AVAILABLE
    )
    location_district = models.CharField(max_length=64)
    location_sector = models.CharField(max_length=64, blank=True)
    main_image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_organic = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "availability"]),
            models.Index(fields=["location_district"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200]
            slug = base
            i = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("marketplace:product_detail", kwargs={"slug": self.slug})

    @property
    def is_available(self):
        return (
            self.availability == self.Availability.AVAILABLE
            and self.quantity_available > 0
        )


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="products/")
    caption = models.CharField(max_length=255, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"Image of {self.product.title}"


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    reference = models.CharField(max_length=32, unique=True, blank=True)
    trader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders_placed",
    )
    farmer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders_received",
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="orders"
    )
    quantity = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    delivery_address = models.CharField(max_length=255, blank=True)
    delivery_district = models.CharField(max_length=64, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order {self.reference} — {self.product}"

    def save(self, *args, **kwargs):
        if not self.reference:
            import secrets

            self.reference = f"SH-{secrets.token_hex(4).upper()}"
        if self.unit_price is None:
            self.unit_price = self.product.price
        self.total_price = (self.unit_price or Decimal("0")) * (
            self.quantity or Decimal("0")
        )
        super().save(*args, **kwargs)


class Inquiry(models.Model):
    """Trader inquiry about a product."""

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="inquiries"
    )
    trader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="inquiries_sent",
    )
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Inquiries"

    def __str__(self):
        return f"Inquiry by {self.trader} on {self.product}"
