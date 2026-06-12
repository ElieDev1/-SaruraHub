from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import InquiryForm, OrderForm, ProductForm
from .models import Category, Inquiry, Order, Product


def product_list(request):
    qs = Product.objects.select_related("farmer", "category")
    category_slug = request.GET.get("category")
    district = request.GET.get("district")
    q = request.GET.get("q")
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    if district:
        qs = qs.filter(location_district__iexact=district)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
    context = {
        "products": qs[:60],
        "categories": Category.objects.filter(is_active=True),
        "selected_category": category_slug,
        "q": q or "",
    }
    return render(request, "marketplace/product_list.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("farmer", "category").prefetch_related("images"),
        slug=slug,
    )
    Product.objects.filter(pk=product.pk).update(views_count=product.views_count + 1)
    inquiry_form = InquiryForm()
    order_form = OrderForm()
    related = Product.objects.filter(category=product.category).exclude(pk=product.pk)[
        :4
    ]
    return render(
        request,
        "marketplace/product_detail.html",
        {
            "product": product,
            "inquiry_form": inquiry_form,
            "order_form": order_form,
            "related_products": related,
        },
    )


def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = category.products.select_related("farmer")
    return render(
        request,
        "marketplace/category.html",
        {"category": category, "products": products},
    )


@login_required
def product_create(request):
    if not request.user.is_farmer:
        return HttpResponseForbidden("Only farmers can list products.")
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            product.save()
            messages.success(request, "Product listed successfully.")
            return redirect("marketplace:product_detail", slug=product.slug)
    else:
        form = ProductForm()
    return render(request, "marketplace/product_form.html", {"form": form})


@login_required
def product_update(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if product.farmer != request.user:
        return HttpResponseForbidden()
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated.")
            return redirect("marketplace:product_detail", slug=product.slug)
    else:
        form = ProductForm(instance=product)
    return render(
        request, "marketplace/product_form.html", {"form": form, "product": product}
    )


@login_required
@require_POST
def product_delete(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if product.farmer != request.user:
        return HttpResponseForbidden()
    product.delete()
    messages.success(request, "Product deleted.")
    return redirect("marketplace:product_list")


@login_required
def place_order(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if not request.user.is_trader:
        return HttpResponseForbidden("Only traders can place orders.")
    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.product = product
            order.trader = request.user
            order.farmer = product.farmer
            order.unit_price = product.price
            order.save()
            messages.success(request, f"Order placed: {order.reference}.")
            return redirect("marketplace:my_orders")
    else:
        form = OrderForm()
    return render(
        request, "marketplace/place_order.html", {"product": product, "form": form}
    )


@login_required
def my_orders(request):
    user = request.user
    orders = Order.objects.select_related("product", "farmer", "trader").filter(
        Q(trader=user) | Q(farmer=user)
    )
    return render(request, "marketplace/my_orders.html", {"orders": orders})


@login_required
def order_detail(request, reference):
    order = get_object_or_404(Order, reference=reference)
    if request.user not in (order.farmer, order.trader) and not request.user.is_staff:
        return HttpResponseForbidden()
    return render(request, "marketplace/order_detail.html", {"order": order})


@login_required
def create_inquiry(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            inq = form.save(commit=False)
            inq.product = product
            inq.trader = request.user
            inq.save()
            messages.success(request, "Inquiry sent to the farmer.")
            return redirect("marketplace:product_detail", slug=product.slug)
    return redirect("marketplace:product_detail", slug=product.slug)
