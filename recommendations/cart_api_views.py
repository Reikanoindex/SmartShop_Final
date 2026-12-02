from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from .cart_views import get_cart_items
from .models import Product


def cart_data(request):
    items, total = get_cart_items(request)

    return {
        "items": [
            {
                "product": {
                    "id": item["product"].id,
                    "name": item["product"].name,
                    "category": item["product"].category,
                    "price": str(item["product"].price),
                    "stock": item["product"].stock,
                },
                "quantity": item["quantity"],
                "subtotal": str(item["subtotal"]),
                "stock_available": item["stock_available"],
            }
            for item in items
        ],
        "total": str(total),
        "quantity": sum(item["quantity"] for item in items),
    }


@require_GET
def cart_detail_api(request):
    return JsonResponse(cart_data(request))


@require_POST
def add_to_cart_api(request, product_id):
    product = Product.objects.filter(id=product_id).first()

    if product is None:
        return JsonResponse(
            {"error": "Product not found."},
            status=404,
        )

    cart = request.session.get("cart", {}).copy()
    current_quantity = cart.get(product.id, 0)

    if product.stock <= current_quantity:
        return JsonResponse(
            {
                "error": (
                    f"No more stock is available for {product.name}."
                ),
            },
            status=400,
        )

    cart[product.id] = current_quantity + 1
    request.session["cart"] = cart

    data = cart_data(request)
    data["message"] = f"{product.name} was added to your cart."

    return JsonResponse(data)


@require_POST
def remove_from_cart_api(request, product_id):
    cart = request.session.get("cart", {}).copy()

    if product_id in cart:
        del cart[product_id]
        request.session["cart"] = cart

    data = cart_data(request)
    data["message"] = "The item was removed."

    return JsonResponse(data)