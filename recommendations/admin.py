from django.contrib import admin
from .models import Product, Customer, Review


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "category", "price", "stock"]
    list_filter = ["category"]
    search_fields = ["id", "name", "description"]


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "budget"]
    search_fields = ["id", "name"]
    filter_horizontal = ["purchased_products", "viewed_products"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = [
        "product",
        "reviewer_name",
        "rating",
        "is_sample",
        "created_at",
    ]
    list_filter = ["rating", "is_sample", "product"]
    search_fields = ["reviewer_name", "comment", "product__name"]
    readonly_fields = ["created_at"]