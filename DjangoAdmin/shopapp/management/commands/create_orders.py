from django.contrib.auth.models import User
from django.core.management import BaseCommand
from shopapp.models import Order, Product


class Command(BaseCommand):
    """Создаёт заказы через get_or_create и связывает их с продуктами."""

    def handle(self, *args, **options):
        self.stdout.write("Создание заказов")
        user = User.objects.order_by("pk").first()
        if not user:
            self.stdout.write(
                self.style.ERROR("Пользователь не найден. Сначала создайте суперпользователя.")
            )
            return

        products = list(Product.objects.all())
        if not products:
            self.stdout.write(
                self.style.ERROR("Товары не найдены. Сначала выполните команду create_products.")
            )
            return

        orders_data = [
            {
                "promocode": "SALE10",
                "delivery_address": "ул. Ленина, д. 123, кв. 4",
                "user": user,
            },
            {
                "promocode": "WELCOME",
                "delivery_address": "пр. Дурова, д. 456",
                "user": user,
            },
        ]
        for item in orders_data:
            order, created = Order.objects.get_or_create(
                promocode=item["promocode"],
                defaults={
                    "delivery_address": item["delivery_address"],
                    "user": item["user"],
                },
            )
            order.products.set(products)
            status = "создан" if created else "обновлён"
            self.stdout.write(f"Заказ #{order.pk} ({status})")
        self.stdout.write(self.style.SUCCESS("Заказы готовы"))
