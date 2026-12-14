from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'address', 'phone']
        widgets = {'address': forms.Textarea(attrs={'rows': 3})}


class SignupForm(UserCreationForm):
    pass
