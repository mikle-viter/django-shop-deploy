from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from .models import Order, Product
from django.core.files.storage import default_storage

MAX_FILE_SIZE = 1024 * 1024  # 1 МБ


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


def upload_file_view(request: HttpRequest) -> HttpResponse:
    context: dict[str, object] = {}

    if request.method == "POST":
        uploaded_file = request.FILES.get("file")
        if not uploaded_file:
            context["error"] = "Выберите файл для загрузки."
            return render(request, "shopapp/upload_file.html", context, status=400)

        if uploaded_file.size > MAX_FILE_SIZE:
            context["error"] = (
                f"Файл слишком большой ({uploaded_file.size} байт). "
                f"Максимальный размер — {MAX_FILE_SIZE} байт (1 МБ)."
            )
            return render(request, "shopapp/upload_file.html", context, status=400)

        saved_path = default_storage.save(f"uploads/{uploaded_file.name}", uploaded_file)
        context["uploaded_filename"] = saved_path

    return render(request, "shopapp/upload_file.html", context)