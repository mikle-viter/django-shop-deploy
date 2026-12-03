from django.urls import path
from .views import orders_list, products_list, shop_index, upload_file_view

app_name = "shopapp"

urlpatterns = [
    path("", shop_index, name="index"),
    path("products/", products_list, name="products_list"),
    path("orders/", orders_list, name="orders_list"),
    path("upload/", upload_file_view, name="upload_file"),
]
