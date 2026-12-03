import json
from unittest.mock import Mock, patch

from django.test import TestCase

from recommendations.assistant_service import answer_question
from recommendations.models import Product


class AssistantStockTests(TestCase):
    def test_excludes_product_that_sells_out_during_ai_request(self):
        available = Product.objects.create(
            id="T001",
            name="Available product",
            category="Electronics",
            price="25.00",
            description="Test product",
            stock=10,
        )
        sold_out = Product.objects.create(
            id="T002",
            name="Sold-out product",
            category="Electronics",
            price="30.00",
            description="Test product",
            stock=1,
        )

        def ai_response(*args, **kwargs):
            Product.objects.filter(pk=sold_out.pk).update(stock=0)
            response = Mock()
            response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "answer": "Here are relevant products.",
                            "product_ids": [sold_out.pk, available.pk],
                        })
                    }
                }]
            }
            return response

        with patch.dict("os.environ", {"GROQ_API_KEY": "test-key"}):
            with patch(
                "recommendations.assistant_service.requests.post",
                side_effect=ai_response,
            ):
                result = answer_question("Suggest a product.")

        self.assertEqual(
            [product.pk for product in result["products"]],
            [available.pk],
        )
