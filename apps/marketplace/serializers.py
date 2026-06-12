from rest_framework import serializers

from .models import Category, Inquiry, Order, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "kind",
            "description",
            "icon",
            "parent",
            "is_active",
            "product_count",
        ]

    def get_product_count(self, obj):
        return obj.products.count()


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image", "caption", "order"]


class ProductSerializer(serializers.ModelSerializer):
    farmer_name = serializers.CharField(source="farmer.get_full_name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "farmer",
            "farmer_name",
            "category",
            "category_name",
            "title",
            "slug",
            "description",
            "price",
            "unit",
            "quantity_available",
            "min_order",
            "availability",
            "location_district",
            "location_sector",
            "main_image",
            "is_organic",
            "is_featured",
            "is_available",
            "views_count",
            "images",
            "created_at",
        ]
        read_only_fields = ["farmer", "slug", "views_count", "created_at"]

    def create(self, validated_data):
        validated_data["farmer"] = self.context["request"].user
        return super().create(validated_data)


class OrderSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    trader_name = serializers.CharField(source="trader.get_full_name", read_only=True)
    farmer_name = serializers.CharField(source="farmer.get_full_name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "reference",
            "trader",
            "trader_name",
            "farmer",
            "farmer_name",
            "product",
            "product_title",
            "quantity",
            "unit_price",
            "total_price",
            "status",
            "status_display",
            "delivery_address",
            "delivery_district",
            "notes",
            "created_at",
        ]
        read_only_fields = [
            "reference",
            "trader",
            "farmer",
            "unit_price",
            "total_price",
            "created_at",
        ]

    def create(self, validated_data):
        request = self.context["request"]
        product = validated_data["product"]
        validated_data["trader"] = request.user
        validated_data["farmer"] = product.farmer
        validated_data["unit_price"] = product.price
        return super().create(validated_data)


class InquirySerializer(serializers.ModelSerializer):
    trader_name = serializers.CharField(source="trader.get_full_name", read_only=True)
    product_title = serializers.CharField(source="product.title", read_only=True)

    class Meta:
        model = Inquiry
        fields = [
            "id",
            "product",
            "product_title",
            "trader",
            "trader_name",
            "message",
            "is_resolved",
            "created_at",
        ]
        read_only_fields = ["trader", "created_at"]

    def create(self, validated_data):
        validated_data["trader"] = self.context["request"].user
        return super().create(validated_data)
