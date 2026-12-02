from decimal import Decimal
from django.core.management import BaseCommand
from shopapp.models import Product


class Command(BaseCommand):
    """Создаёт базовый набор товаров через get_or_create."""

    def handle(self, *args, **options):
        self.stdout.write("Создание товаров")
        products_data = [
            {
                "name": "Ноутбук",
                "description": "Ноутбук для офиса и разработки",
                "price": Decimal("39999.00"),
                "discount": 10,
            },
            {
                "name": "Настольный ПК",
                "description": "Рабочая станция",
                "price": Decimal("29999.00"),
                "discount": 0,
            },
            {
                "name": "Смартфон",
                "description": "Смартфон POCO на каждый день",
                "price": Decimal("19999.00"),
                "discount": 15,
            },
        ]
        for item in products_data:
            product, created = Product.objects.get_or_create(
                name=item["name"],
                defaults={
                    "description": item["description"],
                    "price": item["price"],
                    "discount": item["discount"],
                },
            )
            status = "создан" if created else "уже существует"
            self.stdout.write(f"Товар {product.name!r} ({status})")
        self.stdout.write(self.style.SUCCESS("Товары готовы"))
