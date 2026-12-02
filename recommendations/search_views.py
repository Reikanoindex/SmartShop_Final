from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods

from .models import Product
from .search_service import search_products


@require_http_methods(["GET", "POST"])
def search_page(request):
    query = ""
    products = []
    searched = False
    error_message = ""

    if request.method == "POST":
        query = request.POST.get("q", "").strip()
        searched = True

        if not query:
            error_message = "Please enter a search."
        else:
            try:
                products = search_products(query)
            except ValueError as error:
                error_message = str(error)

    return render(
        request,
        "recommendations/search.html",
        {
            "query": query,
            "products": products,
            "searched": searched,
            "error_message": error_message,
        },
    )


@require_GET
def autocomplete(request):
    query = request.GET.get("q", "").strip()

    if len(query) < 2 or len(query) > 100:
        return JsonResponse({"suggestions": []})

    names = list(
        Product.objects.filter(stock__gt=0)
        .filter(
            Q(name__icontains=query)
            | Q(category__icontains=query)
        )
        .order_by("name")
        .values_list("name", flat=True)
        .distinct()[:6]
    )

    return JsonResponse({"suggestions": names})