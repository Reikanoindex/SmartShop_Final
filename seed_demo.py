from decimal import Decimal
from pathlib import Path
import runpy

from django.conf import settings
from django.db import transaction

from recommendations.data import PRODUCTS
from recommendations.models import Product


with transaction.atomic():
    for item in PRODUCTS:
        Product.objects.get_or_create(
            id=item["id"],
            defaults={
                "name": item["name"],
                "category": item["category"],
                "price": Decimal(str(item["price"])),
                "description": item["description"],
                "stock": 10,
                "attributes": {},
            },
        )

base_dir = Path(settings.BASE_DIR)

runpy.run_path(str(base_dir / "seed_customers.py"))
runpy.run_path(str(base_dir / "seed_reviews.py"))

print("Products in database:", Product.objects.count())
