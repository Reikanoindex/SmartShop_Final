from unittest.mock import patch

from django.test import Client, TestCase

from .models import Product


class CartApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.bands = Product.objects.create(
            id="P005",
            name="Resistance Bands",
            category="Fitness",
            price="19.00",
            description="Bands for strength and mobility exercises.",
            stock=2,
            attributes={},
        )

        cls.bottle = Product.objects.create(
            id="P006",
            name="Sports Water Bottle",
            category="Fitness",
            price="15.00",
            description="A reusable bottle for exercise.",
            stock=10,
            attributes={},
        )

        cls.mat = Product.objects.create(
            id="P004",
            name="Exercise Mat",
            category="Fitness",
            price="29.00",
            description="A padded mat for home exercise.",
            stock=0,
            attributes={},
        )

    def add_bands(self):
        return self.client.post("/api/cart/add/P005/")

    def test_empty_cart(self):
        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "items": [],
                "total": "0.00",
                "quantity": 0,
            },
        )

    def test_add_item_persists_in_session(self):
        response = self.add_bands()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], "19.00")
        self.assertEqual(response.json()["quantity"], 1)

        # A separate request must see the saved cart.
        saved_cart = self.client.get("/api/cart/").json()

        self.assertEqual(saved_cart["items"][0]["product"]["id"], "P005")
        self.assertEqual(saved_cart["items"][0]["quantity"], 1)

    def test_quantity_cannot_exceed_stock(self):
        self.add_bands()
        self.add_bands()

        response = self.add_bands()

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

        saved_cart = self.client.get("/api/cart/").json()

        self.assertEqual(saved_cart["quantity"], 2)
        self.assertEqual(saved_cart["total"], "38.00")

        self.bands.refresh_from_db()
        self.assertEqual(self.bands.stock, 2)

    def test_out_of_stock_product_cannot_be_added(self):
        response = self.client.post("/api/cart/add/P004/")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            self.client.get("/api/cart/").json()["items"],
            [],
        )

    def test_multiple_products_total(self):
        self.add_bands()
        self.add_bands()
        self.client.post("/api/cart/add/P006/")

        cart = self.client.get("/api/cart/").json()

        self.assertEqual(cart["quantity"], 3)
        self.assertEqual(cart["total"], "53.00")
        self.assertEqual(len(cart["items"]), 2)

    def test_remove_deletes_entire_item(self):
        self.add_bands()
        self.add_bands()

        response = self.client.post("/api/cart/remove/P005/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["items"], [])
        self.assertEqual(response.json()["total"], "0.00")

        saved_cart = self.client.get("/api/cart/").json()
        self.assertEqual(saved_cart["quantity"], 0)

    def test_unknown_product_returns_json_404(self):
        response = self.client.post("/api/cart/add/UNKNOWN/")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["error"],
            "Product not found.",
        )

    def test_get_requests_cannot_change_cart(self):
        self.add_bands()

        for url in [
            "/api/cart/add/P005/",
            "/api/cart/remove/P005/",
        ]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 405)

        cart = self.client.get("/api/cart/").json()
        self.assertEqual(cart["quantity"], 1)

    @patch(
        "recommendations.checkout_api_views.recommend_checkout_products"
    )
    def test_mutations_require_csrf(self, mock_recommend):
        client = Client(enforce_csrf_checks=True)

        for url in [
            "/api/cart/add/P005/",
            "/api/cart/remove/P005/",
            "/api/checkout/suggestions/",
        ]:
            with self.subTest(url=url):
                response = client.post(url)
                self.assertEqual(response.status_code, 403)

        mock_recommend.assert_not_called()

    def test_valid_csrf_allows_adding_product(self):
        client = Client(enforce_csrf_checks=True)

        token = client.get("/api/csrf/").json()["csrfToken"]

        response = client.post(
            "/api/cart/add/P005/",
            HTTP_X_CSRFTOKEN=token,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], "19.00")

    @patch(
        "recommendations.checkout_api_views.recommend_checkout_products"
    )
    def test_empty_checkout_does_not_call_ai(self, mock_recommend):
        response = self.client.post("/api/checkout/suggestions/")

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())
        mock_recommend.assert_not_called()

    @patch(
        "recommendations.checkout_api_views.recommend_checkout_products"
    )
    def test_stock_problem_blocks_suggestions(self, mock_recommend):
        self.add_bands()

        Product.objects.filter(id="P005").update(stock=0)

        checkout = self.client.get("/api/checkout/").json()
        self.assertTrue(checkout["stock_problem"])

        response = self.client.post("/api/checkout/suggestions/")

        self.assertEqual(response.status_code, 400)
        mock_recommend.assert_not_called()

    @patch(
        "recommendations.checkout_api_views.recommend_checkout_products"
    )
    def test_suggestions_are_filtered_and_do_not_change_cart(
        self,
        mock_recommend,
    ):
        self.add_bands()

        mock_recommend.return_value = [
            {
                "product": self.bands,
                "reason": "Already in the cart.",
            },
            {
                "product": self.mat,
                "reason": "Out of stock.",
            },
            {
                "product": self.bottle,
                "reason": "Same Fitness category.",
            },
            {
                "product": self.bottle,
                "reason": "Duplicate suggestion.",
            },
        ]

        before = self.client.get("/api/cart/").json()

        response = self.client.post("/api/checkout/suggestions/")

        self.assertEqual(response.status_code, 200)

        suggestions = response.json()["recommendations"]

        self.assertEqual(len(suggestions), 1)
        self.assertEqual(suggestions[0]["product"]["id"], "P006")
        self.assertEqual(
            self.client.get("/api/cart/").json(),
            before,
        )

    @patch(
        "recommendations.checkout_api_views.recommend_checkout_products"
    )
    def test_stock_change_during_ai_request_is_detected(
        self,
        mock_recommend,
    ):
        self.add_bands()

        def change_stock(items):
            Product.objects.filter(id="P005").update(stock=0)
            return []

        mock_recommend.side_effect = change_stock

        response = self.client.post("/api/checkout/suggestions/")

        self.assertEqual(response.status_code, 400)
        self.assertIn("Stock has changed", response.json()["error"])

    @patch(
        "recommendations.checkout_api_views.recommend_checkout_products"
    )
    def test_ai_error_returns_json(self, mock_recommend):
        self.add_bands()

        mock_recommend.side_effect = ValueError(
            "The AI service is temporarily unavailable."
        )

        response = self.client.post("/api/checkout/suggestions/")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["error"],
            "The AI service is temporarily unavailable.",
        )