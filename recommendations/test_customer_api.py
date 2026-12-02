from decimal import Decimal
from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse

from .models import Customer, Product


class CustomerApiTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            id="U001",
            name="Alex Tan",
            interests=["Electronics"],
            budget=Decimal("80.00"),
        )

        self.new_customer = Customer.objects.create(
            id="U004",
            name="New Customer",
            interests=[],
            budget=Decimal("50.00"),
        )

        self.mouse = Product.objects.create(
            id="P001",
            name="Wireless Mouse",
            category="Electronics",
            price=Decimal("25.00"),
            description="A compact wireless mouse.",
            stock=10,
        )

        self.stand = Product.objects.create(
            id="P002",
            name="Laptop Stand",
            category="Electronics",
            price=Decimal("39.00"),
            description="An adjustable laptop stand.",
            stock=10,
        )

        self.expensive = Product.objects.create(
            id="P003",
            name="Premium Headphones",
            category="Electronics",
            price=Decimal("100.00"),
            description="Wireless headphones.",
            stock=10,
        )

        self.unavailable = Product.objects.create(
            id="P004",
            name="Exercise Mat",
            category="Fitness",
            price=Decimal("29.00"),
            description="A padded exercise mat.",
            stock=0,
        )

        self.customer.purchased_products.add(self.mouse)
        self.customer.viewed_products.add(self.stand)

        self.list_url = reverse("api_customers")
        self.recommendations_url = reverse(
            "api_customer_recommendations"
        )

    def suggestion(self, product, reason="Matches the profile."):
        return {
            "id": product.id,
            "reason": reason,
        }

    def test_customer_list_includes_profile_and_history(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

        customers = response.json()["customers"]
        alex = next(
            customer
            for customer in customers
            if customer["id"] == "U001"
        )

        self.assertEqual(alex["name"], "Alex Tan")
        self.assertEqual(alex["budget"], "80.00")
        self.assertEqual(alex["interests"], ["Electronics"])

        self.assertEqual(
            [item["id"] for item in alex["purchased_products"]],
            ["P001"],
        )
        self.assertEqual(
            [item["id"] for item in alex["viewed_products"]],
            ["P002"],
        )

    def test_new_customer_has_empty_history(self):
        response = self.client.get(self.list_url)

        customer = next(
            item
            for item in response.json()["customers"]
            if item["id"] == "U004"
        )

        self.assertEqual(customer["interests"], [])
        self.assertEqual(customer["purchased_products"], [])
        self.assertEqual(customer["viewed_products"], [])

    def test_customer_list_requires_get(self):
        response = self.client.post(self.list_url)

        self.assertEqual(response.status_code, 405)

    def test_recommendations_require_post(self):
        response = self.client.get(self.recommendations_url)

        self.assertEqual(response.status_code, 405)

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_missing_customer_does_not_call_ai(self, mock_ai):
        response = self.client.post(
            self.recommendations_url,
            {"customer_id": ""},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())
        mock_ai.assert_not_called()

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_unknown_customer_returns_json_404(self, mock_ai):
        response = self.client.post(
            self.recommendations_url,
            {"customer_id": "UNKNOWN"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.json())
        mock_ai.assert_not_called()

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_valid_recommendation_uses_catalogue_details(
        self, mock_ai
    ):
        mock_ai.return_value = [
            {
                "id": self.stand.id,
                "name": "Invented product name",
                "price": "0.01",
                "reason": "A viewed Electronics product.",
            }
        ]

        response = self.client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()
        recommendation = data["recommendations"][0]

        self.assertEqual(data["customer_id"], "U001")
        self.assertEqual(
            recommendation["product"]["name"],
            "Laptop Stand",
        )
        self.assertEqual(
            recommendation["product"]["price"],
            "39.00",
        )
        self.assertEqual(
            recommendation["reason"],
            "A viewed Electronics product.",
        )

        mock_ai.assert_called_once_with({
            "id": "U001",
            "name": "Alex Tan",
            "interests": ["Electronics"],
            "budget": 80.0,
        })

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_invalid_and_duplicate_choices_are_filtered(
        self, mock_ai
    ):
        mock_ai.return_value = [
            self.suggestion(self.mouse),
            self.suggestion(self.expensive),
            self.suggestion(self.unavailable),
            {"id": "UNKNOWN", "reason": "Unknown product."},
            self.suggestion(self.stand, " "),
            self.suggestion(self.stand, "A viewed product."),
            self.suggestion(self.stand, "Duplicate choice."),
        ]

        response = self.client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
        )

        self.assertEqual(response.status_code, 200)

        recommendations = response.json()["recommendations"]

        self.assertEqual(len(recommendations), 1)
        self.assertEqual(
            recommendations[0]["product"]["id"],
            self.stand.id,
        )

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_new_customer_can_receive_recommendations(
        self, mock_ai
    ):
        mock_ai.return_value = [
            self.suggestion(self.mouse),
            self.suggestion(self.stand),
        ]

        response = self.client.post(
            self.recommendations_url,
            {"customer_id": self.new_customer.id},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            len(response.json()["recommendations"]),
            2,
        )

        self.assertEqual(
            self.new_customer.purchased_products.count(),
            0,
        )
        self.assertEqual(
            self.new_customer.viewed_products.count(),
            0,
        )

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_stock_change_during_ai_request_is_checked(
        self, mock_ai
    ):
        def change_stock(customer_data):
            Product.objects.filter(id=self.stand.id).update(
                stock=0
            )
            return [self.suggestion(self.stand)]

        mock_ai.side_effect = change_stock

        response = self.client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["recommendations"],
            [],
        )

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_budget_change_during_ai_request_is_checked(
        self, mock_ai
    ):
        def change_budget(customer_data):
            Customer.objects.filter(id=self.customer.id).update(
                budget=Decimal("20.00")
            )
            return [self.suggestion(self.stand)]

        mock_ai.side_effect = change_budget

        response = self.client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["recommendations"],
            [],
        )

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_ai_error_returns_json(self, mock_ai):
        mock_ai.side_effect = ValueError(
            "Could not reach the AI service."
        )

        response = self.client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["error"],
            "Could not reach the AI service.",
        )

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_missing_csrf_token_blocks_ai_request(self, mock_ai):
        client = Client(enforce_csrf_checks=True)

        response = client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
        )

        self.assertEqual(response.status_code, 403)
        mock_ai.assert_not_called()

    @patch(
        "recommendations.customer_api_views.get_recommendations"
    )
    def test_valid_csrf_token_allows_request(self, mock_ai):
        mock_ai.return_value = [
            self.suggestion(self.stand)
        ]

        client = Client(enforce_csrf_checks=True)

        csrf_response = client.get(reverse("api_csrf"))
        token = csrf_response.json()["csrfToken"]

        response = client.post(
            self.recommendations_url,
            {"customer_id": self.customer.id},
            HTTP_X_CSRFTOKEN=token,
        )

        self.assertEqual(response.status_code, 200)
        mock_ai.assert_called_once()