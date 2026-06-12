from rest_framework.routers import DefaultRouter

from .api_views import CategoryViewSet, InquiryViewSet, OrderViewSet, ProductViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("products", ProductViewSet, basename="product")
router.register("orders", OrderViewSet, basename="order")
router.register("inquiries", InquiryViewSet, basename="inquiry")

urlpatterns = router.urls
