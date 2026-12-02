from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .assistant_service import answer_question


@require_http_methods(["GET", "POST"])
def shopping_assistant(request):
    question = ""
    answer = ""
    products = []
    error_message = ""

    if request.method == "POST":
        question = request.POST.get("question", "").strip()

        try:
            result = answer_question(question)
            answer = result["answer"]
            products = result["products"]
        except ValueError as error:
            error_message = str(error)

    return render(
        request,
        "recommendations/assistant.html",
        {
            "question": question,
            "answer": answer,
            "products": products,
            "error_message": error_message,
        },
    )