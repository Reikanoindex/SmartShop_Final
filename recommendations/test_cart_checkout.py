import json
from decimal import Decimal
from unittest.mock import Mock, patch

from django.test import TestCase
from django.urls import reverse

from .models import Product
from .checkout_recommendation_service import recommend_checkout_products


class CartCheckoutTests(TestCase):
    def setUp(self):
        self.bands = Product.objects.create(
            id="P005",
            name="Resistance Bands",
            category="Fitness",
            price=Decimal("19.00"),
            description="Bands for strength exercises.",
            stock=2,
        )

        self.bottle = Product.objects.create(
            id="P006",
            name="Sports Water Bottle",
            category="Fitness",
            price=Decimal("15.00"),
            description="A reusable bottle for exercise.",
            stock=10,
        )

    def add_bands(self):
        return self.client.post(
            reverse("add_to_cart", args=[self.bands.id])
        )

    def test_add_item_and_calculate_total(self):
        response = self.add_bands()

        self.assertRedirects(response, reverse("cart"))
        self.assertEqual(
            self.client.session["cart"],
            {"P005": 1},
        )

        response = self.client.get(reverse("cart"))

        self.assertEqual(
            response.context["cart_total"],
            Decimal("19.00"),
        )

    def test_quantity_cannot_exceed_stock(self):
        self.add_bands()
        self.add_bands()
        self.add_bands()

        self.assertEqual(
            self.client.session["cart"]["P005"],
            2,
        )

        self.bands.refresh_from_db()
        self.assertEqual(self.bands.stock, 2)

    def test_multiple_products_total(self):
        self.add_bands()

        self.client.post(
            reverse("add_to_cart", args=[self.bottle.id])
        )

        response = self.client.get(reverse("cart"))

        self.assertEqual(
            response.context["cart_total"],
            Decimal("34.00"),
        )

    def test_remove_item(self):
        self.add_bands()

        self.client.post(
            reverse("remove_from_cart", args=[self.bands.id])
        )

        self.assertEqual(self.client.session["cart"], {})

        response = self.client.get(reverse("cart"))
        self.assertContains(response, "Your cart is empty.")

    def test_get_request_cannot_add_item(self):
        response = self.client.get(
            reverse("add_to_cart", args=[self.bands.id])
        )

        self.assertEqual(response.status_code, 405)
        self.assertNotIn("cart", self.client.session)

    def test_add_requires_csrf_token(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)

        response = client.post(
            reverse("add_to_cart", args=[self.bands.id])
        )

        self.assertEqual(response.status_code, 403)

    @patch(
        "recommendations.checkout_views.recommend_checkout_products"
    )
    def test_empty_cart_does_not_call_ai(self, mock_recommend):
        response = self.client.post(reverse("checkout"))

        mock_recommend.assert_not_called()
        self.assertContains(
            response,
            "Add a product to your cart before requesting suggestions.",
        )

    @patch(
        "recommendations.checkout_views.recommend_checkout_products"
    )
    def test_stock_change_blocks_suggestions(self, mock_recommend):
        self.add_bands()

        self.bands.stock = 0
        self.bands.save()

        response = self.client.post(reverse("checkout"))

        self.assertTrue(response.context["stock_problem"])
        mock_recommend.assert_not_called()

    @patch(
        "recommendations.checkout_views.recommend_checkout_products"
    )
    def test_suggestions_do_not_change_cart(self, mock_recommend):
        self.add_bands()

        mock_recommend.return_value = [
            {
                "product": self.bottle,
                "reason": "Same Fitness category.",
            }
        ]

        response = self.client.post(reverse("checkout"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            response.context["recommendations_generated"]
        )
        self.assertEqual(
            response.context["cart_total"],
            Decimal("19.00"),
        )
        self.assertEqual(
            self.client.session["cart"],
            {"P005": 1},
        )

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-only-key"})
    @patch(
        "recommendations.checkout_recommendation_service.requests.post"
    )
    def test_ai_candidates_and_response_are_filtered(self, mock_post):
        Product.objects.create(
            id="P004",
            name="Exercise Mat",
            category="Fitness",
            price=Decimal("29.00"),
            description="A mat for stretching.",
            stock=0,
        )

        fake_response = Mock()
        fake_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "recommendations": [
                                    {
                                        "product_id": "P005",
                                        "reason": "Already in cart.",
                                    },
                                    {
                                        "product_id": "P004",
                                        "reason": "Out of stock.",
                                    },
                                    {
                                        "product_id": "UNKNOWN",
                                        "reason": "Unknown product.",
                                    },
                                    {
                                        "product_id": "P006",
                                        "reason": "Same Fitness category.",
                                    },
                                    {
                                        "product_id": "P006",
                                        "reason": "Duplicate.",
                                    },
                                ]
                            }
                        )
                    }
                }
            ]
        }

        mock_post.return_value = fake_response

        results = recommend_checkout_products(
            [{"product": self.bands, "quantity": 1}]
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["product"].id, "P006")

        payload = mock_post.call_args.kwargs["json"]
        supplied_data = json.loads(
            payload["messages"][1]["content"]
        )

        candidate_ids = [
            product["id"]
            for product in supplied_data["available_products"]
        ]

        self.assertEqual(candidate_ids, ["P006"])