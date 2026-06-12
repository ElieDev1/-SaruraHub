from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Profile, UserRole

User = get_user_model()


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    phone_number = forms.CharField(max_length=20, required=False)
    role = forms.ChoiceField(
        choices=[
            (UserRole.FARMER, "Farmer"),
            (UserRole.TRADER, "Trader"),
            (UserRole.EXTENSION_OFFICER, "Extension Officer"),
        ],
        initial=UserRole.FARMER,
    )

    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "role",
            "password1",
            "password2",
        )


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone_number", "avatar"]


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "bio",
            "district",
            "sector",
            "cell",
            "address",
            "farm_size_hectares",
            "business_name",
            "website",
        ]
