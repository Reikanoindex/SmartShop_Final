from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from .assistant_service import answer_question
from .description_service import generate_description
from .models import Product
from .product_recommendation_service import recommend_related_products
from .review_service import summarise_reviews
from .search_service import search_products


def product_data(product):
    return {
        "id": product.id,
        "name": product.name,
        "category": product.category,
        "price": str(product.price),
        "description": product.description,
        "stock": product.stock,
        "attributes": product.attributes,
    }


@require_GET
def product_list(request):
    products = Product.objects.all().order_by("id")

    return JsonResponse({
        "products": [
            product_data(product)
            for product in products
        ],
    })


@require_GET
def csrf_token(request):
    return JsonResponse({
        "csrfToken": get_token(request),
    })


@require_POST
def product_search(request):
    query = request.POST.get("q", "").strip()

    if not query:
        return JsonResponse(
            {"error": "Please enter a search description."},
            status=400,
        )

    if len(query) > 300:
        return JsonResponse(
            {"error": "Please keep your search within 300 characters."},
            status=400,
        )

    try:
        products = search_products(query)
    except ValueError as error:
        return JsonResponse(
            {"error": str(error)},
            status=400,
        )

    return JsonResponse({
        "query": query,
        "products": [
            product_data(product)
            for product in products
        ],
    })


@require_POST
def assistant_answer(request):
    question = request.POST.get("question", "").strip()

    if not question:
        return JsonResponse(
            {"error": "Please enter a question."},
            status=400,
        )

    if len(question) > 500:
        return JsonResponse(
            {"error": "Please keep your question within 500 characters."},
            status=400,
        )

    try:
        result = answer_question(question)
    except ValueError as error:
        return JsonResponse(
            {"error": str(error)},
            status=400,
        )

    return JsonResponse({
        "answer": result["answer"],
        "products": [
            product_data(product)
            for product in result["products"]
        ],
    })


@require_GET
def product_detail_api(request, product_id):
    product = Product.objects.filter(id=product_id).first()

    if product is None:
        return JsonResponse(
            {"error": "Product not found."},
            status=404,
        )

    reviews = list(product.reviews.all()[:50])

    return JsonResponse({
        "product": product_data(product),
        "reviews": [
            {
                "id": review.pk,
                "reviewer_name": review.reviewer_name,
                "rating": review.rating,
                "comment": review.comment,
                "is_sample": review.is_sample,
            }
            for review in reviews
        ],
        "review_count": product.reviews.count(),
        "has_sample_reviews": product.reviews.filter(
            is_sample=True
        ).exists(),
    })


@require_POST
def product_ai_action(request, product_id):
    product = Product.objects.filter(id=product_id).first()

    if product is None:
        return JsonResponse(
            {"error": "Product not found."},
            status=404,
        )

    action = request.POST.get("action", "").strip()

    if action not in {"description", "summary", "recommendations"}:
        return JsonResponse(
            {"error": "Please select a valid product action."},
            status=400,
        )

    try:
        if action == "description":
            return JsonResponse({
                "description": generate_description(product),
            })

        if action == "summary":
            return JsonResponse({
                "review_summary": summarise_reviews(product),
                "has_sample_reviews": product.reviews.filter(
                    is_sample=True
                ).exists(),
            })

        recommendations = recommend_related_products(product)

        return JsonResponse({
            "recommendations": [
                {
                    "product": product_data(item["product"]),
                    "reason": item["reason"],
                }
                for item in recommendations
            ],
        })

    except ValueError as error:
        return JsonResponse(
            {"error": str(error)},
            status=400,
        )