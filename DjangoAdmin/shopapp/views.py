from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from .models import Order, Product


def shop_index(request: HttpRequest) -> HttpResponse:
    return render(request, "shopapp/shop_index.html")


def products_list(request: HttpRequest) -> HttpResponse:
    products = Product.objects.filter(archived=False).order_by("pk")
    context = {
        "products": products,
    }
    return render(request, "shopapp/products_list.html", context=context)


def orders_list(request: HttpRequest) -> HttpResponse:
    orders = (
        Order.objects.select_related("user")
        .prefetch_related("products")
        .order_by("pk")
    )
    context = {
        "orders": orders,
    }
    return render(request, "shopapp/orders_list.html", context=context)