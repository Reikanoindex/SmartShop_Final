from uuid import UUID

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Product, ProductView


@require_POST
def record_product_view(request, product_id):
    product = Product.objects.filter(pk=product_id).first()
    if product is None:
        return JsonResponse({"error": "Product not found."}, status=404)

    try:
        event_id = UUID(request.POST.get("event_id", ""))
    except (ValueError, TypeError, AttributeError):
        return JsonResponse({"error": "Invalid view event ID."}, status=400)

    event, created = ProductView.objects.get_or_create(
        event_id=event_id,
        defaults={"product": product},
    )

    if event.product_id != product.pk:
        return JsonResponse({"error": "Event ID already used."}, status=409)

    return JsonResponse({"recorded": True, "created": created})
