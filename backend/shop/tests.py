from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Category, Product, Order

class ShopTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Abayas", slug="abayas", group="femme")
        self.product = Product.objects.create(name="Abaya Alya", category=category, color="Rose",
            price="79.00", image="/images/abaya-alya.webp")

    def test_catalogue(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["products"][0]["name"], "Abaya Alya")

    def test_order_uses_catalogue_price(self):
        response = self.client.post("/api/orders/", data={
            "name": "Yosra", "email": "yosra@example.com", "phone": "+216 12 345 678", "address": "Paris",
            "items": [{"id": self.product.pk, "quantity": 2, "price": 1}]
        }, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Order.objects.get().total, 158)

    def test_invalid_order_is_not_saved(self):
        response = self.client.post("/api/orders/", data={
            "name": "Yosra", "email": "yosra@example.com", "phone": "+216 12 345 678", "address": "Paris",
            "items": [{"id": self.product.pk, "quantity": 0}]
        }, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_new_order_appears_in_admin_dashboard(self):
        user = get_user_model().objects.create_superuser(username="test_admin", password="test-password")
        self.client.force_login(user)
        response = self.client.post("/api/orders/", data={
            "name": "Cliente test", "email": "client@example.com", "phone": "+216 12 345 678", "address": "Paris",
            "items": [{"id": self.product.pk, "quantity": 1}]
        }, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Order.objects.get().status, Order.Status.NEW)
        dashboard = self.client.get("/admin/")
        self.assertContains(dashboard, "Nouvelles commandes (1)")
        self.assertContains(dashboard, "Cliente test")
