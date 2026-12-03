from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from recommendations.models import Product, ProductView
from recommendations.trend_service import product_view_trend


class TrendTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            id="T001", name="Test mouse", category="Electronics",
            price="25.00", description="Test product", stock=10,
        )
        self.now = timezone.now()
        self.url = reverse("api_product_view", args=[self.product.pk])

    def add_view(self, when):
        event = ProductView.objects.create(
            event_id=uuid4(), product=self.product,
        )
        ProductView.objects.filter(pk=event.pk).update(created_at=when)

    def trend(self):
        with patch(
            "recommendations.trend_service.timezone.now",
            return_value=self.now,
        ):
            return product_view_trend(self.product)

    def test_no_history_is_insufficient(self):
        result = self.trend()
        self.assertFalse(result["sufficient_data"])
        self.assertEqual(result["recent_views"], 0)
        self.assertEqual(result["previous_views"], 0)

    def test_date_boundaries_do_not_overlap(self):
        for when in (
            self.now - timedelta(days=14, seconds=1),
            self.now - timedelta(days=14),
            self.now - timedelta(days=7),
            self.now,
            self.now + timedelta(seconds=1),
        ):
            self.add_view(when)
        result = self.trend()
        self.assertEqual(result["previous_views"], 1)
        self.assertEqual(result["recent_views"], 1)

    def test_increase_with_enough_history(self):
        self.add_view(self.now - timedelta(days=15))
        for _ in range(5):
            self.add_view(self.now - timedelta(days=10))
        for _ in range(6):
            self.add_view(self.now - timedelta(days=1))
        result = self.trend()
        self.assertTrue(result["sufficient_data"])
        self.assertIn("increased", result["summary"])

    def test_small_sample_remains_insufficient(self):
        self.add_view(self.now - timedelta(days=15))
        self.add_view(self.now - timedelta(days=10))
        self.add_view(self.now - timedelta(days=1))
        self.assertFalse(self.trend()["sufficient_data"])

    def test_duplicate_event_is_counted_once(self):
        payload = {"event_id": str(uuid4())}
        first = self.client.post(self.url, payload)
        second = self.client.post(self.url, payload)
        self.assertEqual(first.status_code, 200)
        self.assertTrue(first.json()["created"])
        self.assertEqual(second.status_code, 200)
        self.assertFalse(second.json()["created"])
        self.assertEqual(ProductView.objects.count(), 1)

    def test_invalid_event_is_rejected(self):
        response = self.client.post(self.url, {"event_id": "invalid"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ProductView.objects.count(), 0)

    def test_missing_product_is_rejected(self):
        response = self.client.post(
            reverse("api_product_view", args=["UNKNOWN"]),
            {"event_id": str(uuid4())},
        )
        self.assertEqual(response.status_code, 404)

    def test_get_cannot_record_view(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(ProductView.objects.count(), 0)

    def test_csrf_is_required(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.url, {"event_id": str(uuid4())})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(ProductView.objects.count(), 0)
