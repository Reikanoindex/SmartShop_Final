from django.db import transaction

from recommendations.data import USERS, PURCHASE_HISTORY, VIEW_HISTORY
from recommendations.models import Customer, Product


with transaction.atomic():
    for user in USERS:
        customer, created = Customer.objects.get_or_create(
            id=user["id"],
            defaults={
                "name": user["name"],
                "interests": user["interests"],
                "budget": user["budget"],
            },
        )

        if created:
            customer.purchased_products.set(
                Product.objects.filter(
                    id__in=PURCHASE_HISTORY.get(user["id"], [])
                )
            )

            customer.viewed_products.set(
                Product.objects.filter(
                    id__in=VIEW_HISTORY.get(user["id"], [])
                )
            )

print("Customers in database:", Customer.objects.count())