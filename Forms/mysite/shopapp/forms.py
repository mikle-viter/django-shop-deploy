from django import forms
from .models import Product, Order


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "name", "price", "discount", "description"

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError("Цена не может быть отрицательной.")
        return price

    def clean(self):
        cleaned_data = super().clean()
        discount = cleaned_data.get("discount")
        if discount is not None and not (0 <= discount <= 100):
            self.add_error("discount", "Скидка должна быть в диапазоне от 0 до 100.")
        return cleaned_data


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = "delivery_address", "promocode", "user", "products"
        widgets = {
            "delivery_address": forms.Textarea(attrs={"rows": 3}),
            "products": forms.CheckboxSelectMultiple(),
        }
