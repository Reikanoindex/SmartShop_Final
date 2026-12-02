from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from .ai_service import get_recommendations
from .api_views import product_data
from .models import Customer, Product


@require_GET
def customer_list_api(request):
    customers = Customer.objects.order_by("id").prefetch_related(
        "purchased_products",
        "viewed_products",
    )

    return JsonResponse({
        "customers": [
            {
                "id": customer.id,
                "name": customer.name,
                "interests": customer.interests,
                "budget": str(customer.budget),
                "purchased_products": [
                    product_data(product)
                    for product in customer.purchased_products.all()
                ],
                "viewed_products": [
                    product_data(product)
                    for product in customer.viewed_products.all()
                ],
            }
            for customer in customers
        ],
    })


@require_POST
def customer_recommendations_api(request):
    customer_id = request.POST.get("customer_id", "").strip()

    if not customer_id:
        return JsonResponse(
            {"error": "Please select a customer profile."},
            status=400,
        )

    customer = Customer.objects.filter(id=customer_id).first()

    if customer is None:
        return JsonResponse(
            {"error": "Customer profile was not found."},
            status=404,
        )

    try:
        suggestions = get_recommendations({
            "id": customer.id,
            "name": customer.name,
            "interests": customer.interests,
            "budget": float(customer.budget),
        })
    except ValueError as error:
        return JsonResponse(
            {"error": str(error)},
            status=400,
        )

    # Check current prices, stock and purchases after the AI request.
    customer.refresh_from_db()

    available = Product.objects.filter(
        price__lte=customer.budget,
        stock__gt=0,
    ).exclude(
        id__in=customer.purchased_products.values_list(
            "id", flat=True
        )
    ).in_bulk()

    recommendations = []
    seen = set()

    for suggestion in suggestions:
        product_id = suggestion.get("id")
        reason = suggestion.get("reason")
        product = available.get(product_id)

        if (
            product is None
            or product_id in seen
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            continue

        recommendations.append({
            "product": product_data(product),
            "reason": reason.strip()[:400],
        })
        seen.add(product_id)

        if len(recommendations) == 3:
            break

    return JsonResponse({
        "customer_id": customer.id,
        "recommendations": recommendations,
    })