from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest
from .models import Order, Product


# Задача 4: отображение связи «ко многим» (заказы) на странице деталей продукта
class OrderInline(admin.TabularInline):
    model = Order.products.through
    extra = 0


# Задача 6: групповое действие для архивации записей в таблице
@admin.action(description="Archive products")
def mark_archived(
    modeladmin: admin.ModelAdmin,
    request: HttpRequest,
    queryset: QuerySet[Product],
) -> None:
    queryset.update(archived=True)


# Задача 1: подключение модели Product к админке
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Задача 6: подключение группового действия архивации к модели
    actions = [mark_archived]
    # Задача 4: добавление inline-таблицы заказов на страницу продукта
    inlines = [OrderInline]
    # Задача 2: вывод полей модели Product на страницу списка в админке
    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    list_display_links = "pk", "name"
    ordering = "pk",
    # Задача 3: поиск по строковым (name, description) и числовым (price, discount) полям
    search_fields = "name", "description", "price", "discount"
    # Задача 5: разделение полей на странице деталей по группам
    fieldsets = [
        # Задача 5: базовая группа без названия с полями «Имя» и «Описание»
        (
            None,
            {
                "fields": ("name", "description"),
            },
        ),
        # Задача 5: группа по цене с полями «Цена» и «Скидка»
        (
            "Price options",
            {
                "fields": ("price", "discount"),
                "classes": ("wide",),
            },
        ),
        # Задача 5: свёрнутая секция дополнительных опций с полем архивации
        (
            "Extra options",
            {
                "fields": ("archived",),
                "classes": ("collapse",),
            },
        ),
    ]

    # Задача 2: сокращённое описание для вывода в списке товаров
    def description_short(self, obj: Product) -> str:
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + "..."

    description_short.short_description = "Description"


# Задача 1: подключение модели Order к админке
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Задача 2: вывод полей модели Order на страницу списка в админке
    list_display = "pk", "delivery_address", "promocode", "created_at", "user"
    list_display_links = "pk", "delivery_address"
    ordering = "-pk",
    search_fields = "delivery_address", "promocode"