from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .cart_views import get_cart_items
from .checkout_recommendation_service import recommend_checkout_products


@require_http_methods(["GET", "POST"])
def checkout(request):
    items, total = get_cart_items(request)

    stock_problem = any(
        not item["stock_available"]
        for item in items
    )

    recommendations = []
    recommendation_error = ""
    recommendations_generated = False

    if request.method == "POST":
        if not items:
            recommendation_error = (
                "Add a product to your cart before requesting suggestions."
            )
        elif stock_problem:
            recommendation_error = (
                "Please fix the stock issues in your cart first."
            )
        else:
            try:
                recommendations = recommend_checkout_products(items)
                recommendations_generated = True
            except ValueError as error:
                recommendation_error = str(error)

    return render(
        request,
        "recommendations/checkout.html",
        {
            "cart_items": items,
            "cart_total": total,
            "stock_problem": stock_problem,
            "recommendations": recommendations,
            "recommendation_error": recommendation_error,
            "recommendations_generated": recommendations_generated,
        },
    )