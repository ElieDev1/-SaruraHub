from django import forms

from .models import Inquiry, Order, Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "category",
            "title",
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
        ]


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["quantity", "delivery_address", "delivery_district", "notes"]


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}
