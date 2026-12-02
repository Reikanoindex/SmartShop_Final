from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods

from .models import Product
from .review_service import summarise_reviews
from .description_service import generate_description
from .product_recommendation_service import recommend_related_products


@require_http_methods(["GET", "POST"])
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    review_summary = None
    ai_description = ""
    summary_error = ""
    description_error = ""

    related_products = []
    recommendation_error = ""
    recommendations_generated = False

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "summary":
            try:
                review_summary = summarise_reviews(product)
            except ValueError as error:
                summary_error = str(error)

        elif action == "description":
            try:
                ai_description = generate_description(product)
            except ValueError as error:
                description_error = str(error)

        elif action == "recommendations":
            try:
                related_products = recommend_related_products(product)
                recommendations_generated = True
            except ValueError as error:
                recommendation_error = str(error)

    return render(
        request,
        "recommendations/product_detail.html",
        {
            "product": product,
            "reviews": product.reviews.all(),
            "review_summary": review_summary,
            "ai_description": ai_description,
            "summary_error": summary_error,
            "description_error": description_error,
            "has_sample_reviews": product.reviews.filter(
                is_sample=True
            ).exists(),
            "related_products": related_products,
            "recommendation_error": recommendation_error,
            "recommendations_generated": recommendations_generated,
        },
    )