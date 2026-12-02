from django.db import transaction

from recommendations.models import Product, Review


sample_reviews = [
    {
        "product_id": "P001",
        "reviewer_name": "Sample Reviewer A",
        "rating": 5,
        "comment": "Compact and comfortable for everyday computer work.",
    },
    {
        "product_id": "P001",
        "reviewer_name": "Sample Reviewer B",
        "rating": 3,
        "comment": "Easy to carry, but too small for my hand.",
    },
    {
        "product_id": "P002",
        "reviewer_name": "Sample Reviewer C",
        "rating": 5,
        "comment": "The adjustable height makes my desk setup more comfortable.",
    },
    {
        "product_id": "P002",
        "reviewer_name": "Sample Reviewer D",
        "rating": 3,
        "comment": "Useful for my laptop, but takes up space on a small desk.",
    },
    {
        "product_id": "P005",
        "reviewer_name": "Sample Reviewer E",
        "rating": 5,
        "comment": "Useful for strength exercises and easy to store.",
    },
    {
        "product_id": "P005",
        "reviewer_name": "Sample Reviewer F",
        "rating": 3,
        "comment": "Good for basic exercises, but I wanted stronger resistance.",
    },
]


with transaction.atomic():
    for item in sample_reviews:
        product = Product.objects.get(id=item["product_id"])

        review, created = Review.objects.get_or_create(
            product=product,
            reviewer_name=item["reviewer_name"],
            is_sample=True,
            defaults={
                "rating": item["rating"],
                "comment": item["comment"],
            },
        )

        if created:
            review.full_clean()

print(
    "Fictional sample reviews:",
    Review.objects.filter(is_sample=True).count(),
)