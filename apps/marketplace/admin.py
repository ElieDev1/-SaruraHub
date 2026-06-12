from django.contrib import admin

from .models import Category, Inquiry, Order, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "parent", "is_active", "created_at")
    list_filter = ("kind", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "farmer",
        "category",
        "price",
        "unit",
        "availability",
        "location_district",
        "is_featured",
        "created_at",
    )
    list_filter = ("category", "availability", "is_organic", "is_featured")
    search_fields = ("title", "description", "farmer__username", "location_district")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductImageInline]
    raw_id_fields = ("farmer",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "product",
        "trader",
        "farmer",
        "quantity",
        "total_price",
        "status",
        "created_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("reference", "product__title", "trader__username", "farmer__username")
    readonly_fields = ("reference", "total_price")


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("product", "trader", "is_resolved", "created_at")
    list_filter = ("is_resolved",)
    search_fields = ("product__title", "trader__username", "message")
