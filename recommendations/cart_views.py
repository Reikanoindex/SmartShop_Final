from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .models import Product


def get_cart_items(request):
    cart = request.session.get("cart", {})
    products = Product.objects.in_bulk(cart.keys())

    items = []
    total = Decimal("0.00")

    for product_id, quantity in cart.items():
        product = products.get(product_id)

        if product is None:
            continue

        subtotal = product.price * quantity
        total += subtotal

        items.append(
            {
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
                "stock_available": product.stock >= quantity,
            }
        )

    return items, total


@require_GET
def cart_detail(request):
    items, total = get_cart_items(request)

    return render(
        request,
        "recommendations/cart.html",
        {
            "cart_items": items,
            "cart_total": total,
        },
    )


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get("cart", {})
    current_quantity = cart.get(product.id, 0)

    if product.stock <= current_quantity:
        messages.error(
            request,
            f"No more stock is available for {product.name}.",
        )
    else:
        cart[product.id] = current_quantity + 1
        request.session["cart"] = cart

        messages.success(
            request,
            f"{product.name} was added to your cart.",
        )

    return redirect("cart")


@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get("cart", {})

    if product_id in cart:
        del cart[product_id]
        request.session["cart"] = cart
        messages.success(request, "The item was removed.")

    return redirect("cart")