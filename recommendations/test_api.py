from unittest.mock import patch

from django.test import Client, TestCase

from .models import Product


class ProductApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mouse = Product.objects.create(
            id="P001",
            name="Wireless Mouse",
            category="Electronics",
            price="25.00",
            description="A compact wireless mouse.",
            stock=10,
            attributes={},
        )

    def test_product_list_returns_json(self):
        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["Content-Type"],
            "application/json",
        )

        products = response.json()["products"]

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["id"], "P001")
        self.assertEqual(products[0]["price"], "25.00")
        self.assertEqual(products[0]["stock"], 10)

    def test_csrf_endpoint_returns_token(self):
        response = self.client.get("/api/csrf/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["csrfToken"])
        self.assertIn("csrftoken", response.cookies)

    @patch("recommendations.api_views.answer_question")
    def test_assistant_returns_answer_and_product(self, mock_answer):
        mock_answer.return_value = {
            "answer": "The Wireless Mouse has 10 units available.",
            "products": [self.mouse],
        }

        response = self.client.post(
            "/api/assistant/",
            {"question": "Is the Wireless Mouse in stock?"},
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(
            data["answer"],
            "The Wireless Mouse has 10 units available.",
        )
        self.assertEqual(data["products"][0]["id"], "P001")
        self.assertEqual(data["products"][0]["stock"], 10)

        mock_answer.assert_called_once_with(
            "Is the Wireless Mouse in stock?"
        )

    @patch("recommendations.api_views.answer_question")
    def test_assistant_can_return_no_products(self, mock_answer):
        mock_answer.return_value = {
            "answer": "Battery life is not provided in the catalogue.",
            "products": [],
        }

        response = self.client.post(
            "/api/assistant/",
            {"question": "What is the battery life?"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["products"], [])
        self.assertIn(
            "not provided",
            response.json()["answer"],
        )

    @patch("recommendations.api_views.answer_question")
    def test_invalid_questions_do_not_call_ai(self, mock_answer):
        for question in ["", "   ", "x" * 501]:
            with self.subTest(question_length=len(question)):
                response = self.client.post(
                    "/api/assistant/",
                    {"question": question},
                )

                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json())

        mock_answer.assert_not_called()

    @patch("recommendations.api_views.answer_question")
    def test_assistant_service_error_returns_json(self, mock_answer):
        mock_answer.side_effect = ValueError(
            "The assistant is temporarily unavailable."
        )

        response = self.client.post(
            "/api/assistant/",
            {"question": "Which products are available?"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["error"],
            "The assistant is temporarily unavailable.",
        )

    @patch("recommendations.api_views.answer_question")
    def test_assistant_rejects_get_requests(self, mock_answer):
        response = self.client.get("/api/assistant/")

        self.assertEqual(response.status_code, 405)
        mock_answer.assert_not_called()

    @patch("recommendations.api_views.answer_question")
    def test_assistant_requires_csrf_token(self, mock_answer):
        client = Client(enforce_csrf_checks=True)

        response = client.post(
            "/api/assistant/",
            {"question": "Is the Wireless Mouse in stock?"},
        )

        self.assertEqual(response.status_code, 403)
        mock_answer.assert_not_called()

    @patch("recommendations.api_views.answer_question")
    def test_assistant_accepts_valid_csrf_token(self, mock_answer):
        mock_answer.return_value = {
            "answer": "The Wireless Mouse is available.",
            "products": [self.mouse],
        }

        client = Client(enforce_csrf_checks=True)

        token_response = client.get("/api/csrf/")
        token = token_response.json()["csrfToken"]

        response = client.post(
            "/api/assistant/",
            {"question": "Is the Wireless Mouse available?"},
            HTTP_X_CSRFTOKEN=token,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["products"][0]["id"],
            "P001",
        )

    @patch("recommendations.api_views.search_products")
    def test_search_returns_products(self, mock_search):
        mock_search.return_value = [self.mouse]

        response = self.client.post(
            "/api/search/",
            {"q": "wireless mouse under $30"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["products"][0]["id"],
            "P001",
        )

        mock_search.assert_called_once_with(
            "wireless mouse under $30"
        )

    @patch("recommendations.api_views.search_products")
    def test_invalid_search_does_not_call_ai(self, mock_search):
        for query in ["", "   ", "x" * 301]:
            with self.subTest(query_length=len(query)):
                response = self.client.post(
                    "/api/search/",
                    {"q": query},
                )

                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json())

        mock_search.assert_not_called()

    def test_autocomplete_excludes_out_of_stock_products(self):
        Product.objects.create(
            id="P002",
            name="Wireless Keyboard",
            category="Electronics",
            price="30.00",
            description="A wireless keyboard.",
            stock=0,
            attributes={},
        )

        response = self.client.get(
            "/api/autocomplete/",
            {"q": "wire"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["suggestions"],
            ["Wireless Mouse"],
        )