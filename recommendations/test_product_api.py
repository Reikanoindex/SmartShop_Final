from decimal import Decimal
from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse

from .models import Product, Review


class ProductApiTests(TestCase):
    def setUp(self):
        self.mouse = Product.objects.create(
            id="P001",
            name="Wireless Mouse",
            category="Electronics",
            price=Decimal("25.00"),
            description="A compact wireless mouse.",
            stock=10,
            attributes={"colour": "Black"},
        )

        self.stand = Product.objects.create(
            id="P002",
            name="Laptop Stand",
            category="Electronics",
            price=Decimal("39.00"),
            description="An adjustable laptop stand.",
            stock=10,
        )

        self.review = Review.objects.create(
            product=self.mouse,
            reviewer_name="Sample Reviewer",
            rating=3,
            comment="Easy to carry, but too small for my hand.",
            is_sample=True,
        )

        self.detail_url = reverse(
            "api_product_detail",
            args=[self.mouse.id],
        )
        self.ai_url = reverse(
            "api_product_ai",
            args=[self.mouse.id],
        )

    def test_product_detail_returns_catalogue_and_reviews(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["product"]["id"], "P001")
        self.assertEqual(data["product"]["name"], "Wireless Mouse")
        self.assertEqual(data["product"]["price"], "25.00")
        self.assertEqual(data["product"]["stock"], 10)
        self.assertEqual(
            data["product"]["attributes"],
            {"colour": "Black"},
        )

        self.assertEqual(data["review_count"], 1)
        self.assertTrue(data["has_sample_reviews"])
        self.assertEqual(len(data["reviews"]), 1)
        self.assertEqual(
            data["reviews"][0]["comment"],
            self.review.comment,
        )
        self.assertTrue(data["reviews"][0]["is_sample"])

    def test_product_without_reviews_returns_empty_list(self):
        url = reverse(
            "api_product_detail",
            args=[self.stand.id],
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["reviews"], [])
        self.assertEqual(data["review_count"], 0)
        self.assertFalse(data["has_sample_reviews"])

    def test_unknown_product_returns_json_404(self):
        url = reverse(
            "api_product_detail",
            args=["UNKNOWN"],
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["error"],
            "Product not found.",
        )

    def test_product_detail_requires_get(self):
        response = self.client.post(self.detail_url)

        self.assertEqual(response.status_code, 405)

    def test_product_ai_requires_post(self):
        response = self.client.get(self.ai_url)

        self.assertEqual(response.status_code, 405)

    def test_invalid_action_does_not_call_services(self):
        with (
            patch(
                "recommendations.api_views.generate_description"
            ) as description,
            patch(
                "recommendations.api_views.summarise_reviews"
            ) as summary,
            patch(
                "recommendations.api_views.recommend_related_products"
            ) as recommendations,
        ):
            for action in ("", "unknown"):
                with self.subTest(action=action):
                    response = self.client.post(
                        self.ai_url,
                        {"action": action},
                    )

                    self.assertEqual(response.status_code, 400)
                    self.assertIn("error", response.json())

            description.assert_not_called()
            summary.assert_not_called()
            recommendations.assert_not_called()

    @patch("recommendations.api_views.generate_description")
    def test_unknown_product_does_not_call_ai(self, mock_ai):
        url = reverse(
            "api_product_ai",
            args=["UNKNOWN"],
        )

        response = self.client.post(
            url,
            {"action": "description"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.json())
        mock_ai.assert_not_called()

    @patch("recommendations.api_views.generate_description")
    def test_description_is_returned_without_changing_product(
        self, mock_ai
    ):
        original_description = self.mouse.description
        mock_ai.return_value = "An alternative product description."

        response = self.client.post(
            self.ai_url,
            {"action": "description"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["description"],
            "An alternative product description.",
        )

        mock_ai.assert_called_once_with(self.mouse)

        self.mouse.refresh_from_db()

        self.assertEqual(
            self.mouse.description,
            original_description,
        )

    @patch("recommendations.api_views.summarise_reviews")
    def test_review_summary_includes_sample_label(self, mock_ai):
        mock_ai.return_value = {
            "summary": "Easy to carry, but small for one reviewer.",
            "pros": ["Easy to carry"],
            "cons": ["Too small for one reviewer"],
            "review_count": 1,
        }

        response = self.client.post(
            self.ai_url,
            {"action": "summary"},
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(
            data["review_summary"],
            mock_ai.return_value,
        )
        self.assertTrue(data["has_sample_reviews"])
        mock_ai.assert_called_once_with(self.mouse)

        self.review.refresh_from_db()

        self.assertEqual(
            self.review.comment,
            "Easy to carry, but too small for my hand.",
        )

    @patch("recommendations.api_views.summarise_reviews")
    def test_real_reviews_do_not_get_sample_flag(self, mock_ai):
        self.review.is_sample = False
        self.review.save(update_fields=["is_sample"])

        mock_ai.return_value = {
            "summary": "Easy to carry.",
            "pros": ["Easy to carry"],
            "cons": [],
            "review_count": 1,
        }

        response = self.client.post(
            self.ai_url,
            {"action": "summary"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["has_sample_reviews"])

    @patch(
        "recommendations.api_views.recommend_related_products"
    )
    def test_related_products_are_serialised(self, mock_ai):
        mock_ai.return_value = [
            {
                "product": self.stand,
                "reason": "Another Electronics product.",
            }
        ]

        response = self.client.post(
            self.ai_url,
            {"action": "recommendations"},
        )

        self.assertEqual(response.status_code, 200)

        recommendations = response.json()["recommendations"]

        self.assertEqual(len(recommendations), 1)
        self.assertEqual(
            recommendations[0]["product"]["id"],
            "P002",
        )
        self.assertEqual(
            recommendations[0]["product"]["price"],
            "39.00",
        )
        self.assertEqual(
            recommendations[0]["reason"],
            "Another Electronics product.",
        )

        mock_ai.assert_called_once_with(self.mouse)

    @patch(
        "recommendations.api_views.recommend_related_products"
    )
    def test_empty_recommendations_return_empty_list(
        self, mock_ai
    ):
        mock_ai.return_value = []

        response = self.client.post(
            self.ai_url,
            {"action": "recommendations"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["recommendations"],
            [],
        )

    def test_service_errors_return_json(self):
        services = {
            "description": "generate_description",
            "summary": "summarise_reviews",
            "recommendations": "recommend_related_products",
        }

        for action, service in services.items():
            with self.subTest(action=action):
                with patch(
                    f"recommendations.api_views.{service}",
                    side_effect=ValueError(
                        "The AI response could not be used."
                    ),
                ):
                    response = self.client.post(
                        self.ai_url,
                        {"action": action},
                    )

                self.assertEqual(response.status_code, 400)
                self.assertEqual(
                    response.json()["error"],
                    "The AI response could not be used.",
                )

    def test_missing_csrf_blocks_all_ai_actions(self):
        client = Client(enforce_csrf_checks=True)

        with (
            patch(
                "recommendations.api_views.generate_description"
            ) as description,
            patch(
                "recommendations.api_views.summarise_reviews"
            ) as summary,
            patch(
                "recommendations.api_views.recommend_related_products"
            ) as recommendations,
        ):
            for action in (
                "description",
                "summary",
                "recommendations",
            ):
                with self.subTest(action=action):
                    response = client.post(
                        self.ai_url,
                        {"action": action},
                    )

                    self.assertEqual(response.status_code, 403)

            description.assert_not_called()
            summary.assert_not_called()
            recommendations.assert_not_called()

    @patch("recommendations.api_views.generate_description")
    def test_valid_csrf_allows_description_request(self, mock_ai):
        mock_ai.return_value = "An alternative description."

        client = Client(enforce_csrf_checks=True)
        csrf_response = client.get(reverse("api_csrf"))
        token = csrf_response.json()["csrfToken"]

        response = client.post(
            self.ai_url,
            {"action": "description"},
            HTTP_X_CSRFTOKEN=token,
        )

        self.assertEqual(response.status_code, 200)
        mock_ai.assert_called_once_with(self.mouse)