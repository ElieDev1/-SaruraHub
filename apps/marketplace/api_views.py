from django.db.models import Q
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsOwnerOrReadOnly

from .models import Category, Inquiry, Order, Product
from .serializers import (
    CategorySerializer,
    InquirySerializer,
    OrderSerializer,
    ProductSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class IsFarmerOrReadOnly(IsOwnerOrReadOnly):
    owner_field = "farmer"


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("farmer", "category").prefetch_related(
        "images"
    )
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsFarmerOrReadOnly]
    lookup_field = "slug"
    filterset_fields = [
        "category",
        "availability",
        "location_district",
        "is_organic",
        "is_featured",
    ]
    search_fields = ["title", "description", "location_district", "location_sector"]
    ordering_fields = ["price", "created_at", "views_count"]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        Product.objects.filter(pk=instance.pk).update(
            views_count=instance.views_count + 1
        )
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def mine(self, request):
        qs = self.get_queryset().filter(farmer=request.user)
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page or qs, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return (
            Order.objects.select_related("trader", "farmer", "product")
            .filter(Q(trader=user) | Q(farmer=user))
            .distinct()
        )

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        order = self.get_object()
        if order.farmer != request.user:
            return Response({"detail": "Only the farmer can confirm."}, status=403)
        order.status = Order.Status.CONFIRMED
        order.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(order).data)


class InquiryViewSet(viewsets.ModelViewSet):
    serializer_class = InquirySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Inquiry.objects.select_related("product", "trader").filter(
            Q(trader=user) | Q(product__farmer=user)
        )
