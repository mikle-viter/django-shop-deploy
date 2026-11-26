from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def shop_index(request: HttpRequest) -> HttpResponse:
    products = [
        {"name": "Сварочный аппарат Edon", "price": 4250},
        {"name": "Компрессор Boxbot v50", "price": 10200},
        {"name": "Генератор Finepower 3800", "price": 23000},
    ]
    context = {
        "products": products,
        "customer_name": "Витер Михаил",
        "note": "",
    }
    return render(request, "shopapp/shop_index.html", context=context)