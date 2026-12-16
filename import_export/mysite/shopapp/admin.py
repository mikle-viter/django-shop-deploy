from django.contrib import admin, messages
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponseRedirect
from .models import Product, Order, ProductImage
from .admin_mixins import ExportAsCSVMixin
import csv
from io import TextIOWrapper
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import render
from django.urls import path
from .forms import CSVImportForm


class OrderInline(admin.TabularInline):
    model = Product.orders.through


class ProductInline(admin.StackedInline):
    model = ProductImage


@admin.action(description="Archive products")
def mark_archived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=True)


@admin.action(description="Unarchive products")
def mark_unarchived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    actions = [
        mark_archived,
        mark_unarchived,
        "export_csv",
    ]
    inlines = [
        OrderInline,
        ProductInline,
    ]
    # list_display = "pk", "name", "description", "price", "discount"
    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    list_display_links = "pk", "name"
    ordering = "-name", "pk"
    search_fields = "name", "description"
    fieldsets = [
        (None, {
           "fields": ("name", "description"),
        }),
        ("Price options", {
            "fields": ("price", "discount"),
            "classes": ("wide", "collapse"),
        }),
        ("Images", {
            "fields": ("preview", ),
        }),
        ("Extra options", {
            "fields": ("archived",),
            "classes": ("collapse",),
            "description": "Extra options. Field 'archived' is for soft delete",
        })
    ]

    def description_short(self, obj: Product) -> str:
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + "..."


# admin.site.register(Product, ProductAdmin)


# class ProductInline(admin.TabularInline):
class ProductInline(admin.StackedInline):
    model = Order.products.through


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    change_list_template = "shopapp/orders_changelist.html"
    inlines = [
        ProductInline,
    ]
    list_display = "delivery_address", "promocode", "created_at", "user_verbose"

    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")

    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username

    def import_csv(self, request: HttpRequest):
        if request.method == "GET":
            form = CSVImportForm()
            context = {"form": form}
            return render(request, "admin/csv_form.html", context)

        form = CSVImportForm(request.POST, request.FILES)
        if not form.is_valid():
            return render(request, "admin/csv_form.html", {"form": form})

        csv_file = TextIOWrapper(
            form.cleaned_data["csv_file"].file,
            encoding=request.encoding or "utf-8",
        )
        reader = csv.DictReader(csv_file)

        created_count = 0
        with transaction.atomic():
            for row in reader:
                user_id = int(row["user_id"])
                user = User.objects.get(pk=user_id)
                order = Order.objects.create(
                    delivery_address=row.get("delivery_address", ""),
                    promocode=row.get("promocode", ""),
                    user=user,
                )
                raw_products = (row.get("products") or "").strip()
                if raw_products:
                    product_ids = [
                        int(pid.strip())
                        for pid in raw_products.split(";")
                        if pid.strip()
                    ]
                    order.products.set(Product.objects.filter(pk__in=product_ids))
                created_count += 1

        self.message_user(
            request,
            f"Imported {created_count} orders from CSV.",
            level=messages.SUCCESS,
        )
        return HttpResponseRedirect("..")

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "import-csv/",
                self.admin_site.admin_view(self.import_csv),
                name="shopapp_order_import_csv",
            ),
        ]
        return custom_urls + urls
