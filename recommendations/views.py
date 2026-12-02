from django.shortcuts import render

from .ai_service import get_recommendations
from .models import Customer, Product


def home(request):
    users = Customer.objects.all()

    if request.method == "POST":
        user_id = request.POST.get("user", "U001")
    else:
        user_id = request.GET.get("user", "U001")

    selected_user = users.filter(id=user_id).first()

    if selected_user is None:
        selected_user = users.first()

    recommendations = []
    error_message = ""
    generated = False
    purchased_products = []
    viewed_products = []

    if selected_user is not None:
        purchased_products = selected_user.purchased_products.all()
        viewed_products = selected_user.viewed_products.all()

        if request.method == "POST":
            customer_data = {
                "id": selected_user.id,
                "name": selected_user.name,
                "interests": selected_user.interests,
                "budget": float(selected_user.budget),
            }

            try:
                recommendations = get_recommendations(customer_data)
                generated = True
            except ValueError as error:
                error_message = str(error)

    return render(
        request,
        "recommendations/home.html",
        {
            "users": users,
            "selected_user": selected_user,
            "products": Product.objects.all(),
            "purchased_products": purchased_products,
            "viewed_products": viewed_products,
            "recommendations": recommendations,
            "error_message": error_message,
            "generated": generated,
        },
    )