from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from .api_views import product_data
from .cart_api_views import cart_data
from .cart_views import get_cart_items
from .checkout_recommendation_service import recommend_checkout_products


@require_GET
def checkout_detail_api(request):
    data = cart_data(request)

    data["stock_problem"] = any(
        not item["stock_available"]
        for item in data["items"]
    )

    return JsonResponse(data)


@require_POST
def checkout_suggestions_api(request):
    items, total = get_cart_items(request)

    if not items:
        return JsonResponse(
            {
                "error": (
                    "Add a product to your cart before requesting suggestions."
                ),
            },
            status=400,
        )

    if any(not item["stock_available"] for item in items):
        return JsonResponse(
            {
                "error": "Please fix the stock issues in your cart first.",
            },
            status=400,
        )

    try:
        recommendations = recommend_checkout_products(items)
    except ValueError as error:
        return JsonResponse(
            {"error": str(error)},
            status=400,
        )

    # Check current stock and cart contents again after the AI request.
    current_items, current_total = get_cart_items(request)

    if any(not item["stock_available"] for item in current_items):
        return JsonResponse(
            {
                "error": "Stock has changed. Please review your cart.",
            },
            status=400,
        )

    original_cart = {
        item["product"].id: item["quantity"]
        for item in items
    }

    current_cart = {
        item["product"].id: item["quantity"]
        for item in current_items
    }

    if original_cart != current_cart or total != current_total:
        return JsonResponse(
            {
                "error": (
                    "Your cart has changed. Refresh checkout and try again."
                ),
            },
            status=409,
        )

    suggested_ids = [
        item["product"].id
        for item in recommendations
    ]

    from .models import Product

    available_products = Product.objects.filter(
        id__in=suggested_ids,
        stock__gt=0,
    ).exclude(
        id__in=current_cart,
    ).in_bulk()

    suggestions = []
    seen = set()

    for item in recommendations:
        product_id = item["product"].id

        if product_id not in available_products or product_id in seen:
            continue

        suggestions.append({
            "product": product_data(available_products[product_id]),
            "reason": item["reason"],
        })

        seen.add(product_id)

    return JsonResponse({
        "recommendations": suggestions,
    })