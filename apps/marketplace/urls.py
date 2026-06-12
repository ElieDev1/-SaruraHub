from django.urls import path

from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("category/<slug:slug>/", views.category_view, name="category"),
    path("products/new/", views.product_create, name="product_create"),
    path("products/<slug:slug>/", views.product_detail, name="product_detail"),
    path("products/<slug:slug>/edit/", views.product_update, name="product_update"),
    path("products/<slug:slug>/delete/", views.product_delete, name="product_delete"),
    path("products/<slug:slug>/order/", views.place_order, name="place_order"),
    path("products/<slug:slug>/inquire/", views.create_inquiry, name="create_inquiry"),
    path("orders/", views.my_orders, name="my_orders"),
    path("orders/<str:reference>/", views.order_detail, name="order_detail"),
]
