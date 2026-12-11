from django.test import TestCase
from django.contrib.auth.models import Permission, User
from django.urls import reverse

from shopapp.models import Order, Product


class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.username = "order_viewer_test"
        cls.password = "TestPass123!"
        cls.user = User.objects.create_user(
            username=cls.username,
            password=cls.password,
        )
        permission = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.user)
        self.order = Order.objects.create(
            delivery_address="123 Test Street, Apt 4",
            promocode="TESTCODE2026",
            user=self.user,
        )

    def tearDown(self):
        self.order.delete()

    def test_order_details(self):
        url = reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)
        self.assertIn("object", response.context)
        self.assertEqual(response.context["object"].pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    fixtures = [
        "users.json",
        "products.json",
        "orders.json",
    ]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.staff_user = User.objects.create_user(
            username="staff_exporter_test",
            password="StaffPass123!",
            is_staff=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.staff_user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.staff_user)

    def test_orders_export_view(self):
        url = reverse("shopapp:orders_export")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("orders", data)
        self.assertGreater(len(data["orders"]), 0)
        self.assertGreater(len(data["orders"][0]["products"]), 0)

        expected_orders = [
            {
                "id": order.pk,
                "delivery_address": order.delivery_address,
                "promocode": order.promocode,
                "user_id": order.user_id,
                "products": [product.pk for product in order.products.all()],
            }
            for order in Order.objects.order_by("pk").select_related("user").prefetch_related("products")
        ]
        self.assertEqual(data["orders"], expected_orders)