from django.contrib import admin
from django.urls import path

from recommendations.views import home
from recommendations.product_views import product_detail
from recommendations.search_views import search_page, autocomplete
from recommendations.assistant_views import shopping_assistant

from recommendations.cart_views import (
    cart_detail,
    add_to_cart,
    remove_from_cart,
)

from recommendations.cart_api_views import (
    cart_detail_api,
    add_to_cart_api,
    remove_from_cart_api,
)

from recommendations.checkout_views import checkout

from recommendations.checkout_api_views import (
    checkout_detail_api,
    checkout_suggestions_api,
)

from recommendations.customer_api_views import (
    customer_list_api,
    customer_recommendations_api,
)

from recommendations.api_views import (
    product_list,
    csrf_token,
    product_search,
    assistant_answer,
    product_detail_api,
    product_ai_action,
)


from recommendations.trend_views import record_product_view


urlpatterns = [
    path(
        "api/products/<str:product_id>/view/",
        record_product_view,
        name="api_product_view",
    ),
    # Customer APIs
    path(
        "api/customers/",
        customer_list_api,
        name="api_customers",
    ),
    path(
        "api/customer-recommendations/",
        customer_recommendations_api,
        name="api_customer_recommendations",
    ),

    # Product APIs
    path(
        "api/products/",
        product_list,
        name="api_products",
    ),
    path(
        "api/products/<str:product_id>/",
        product_detail_api,
        name="api_product_detail",
    ),
    path(
        "api/products/<str:product_id>/ai/",
        product_ai_action,
        name="api_product_ai",
    ),

    # Search and assistant APIs
    path(
        "api/csrf/",
        csrf_token,
        name="api_csrf",
    ),
    path(
        "api/search/",
        product_search,
        name="api_search",
    ),
    path(
        "api/autocomplete/",
        autocomplete,
        name="api_autocomplete",
    ),
    path(
        "api/assistant/",
        assistant_answer,
        name="api_assistant",
    ),

    # Cart APIs
    path(
        "api/cart/",
        cart_detail_api,
        name="api_cart",
    ),
    path(
        "api/cart/add/<str:product_id>/",
        add_to_cart_api,
        name="api_add_to_cart",
    ),
    path(
        "api/cart/remove/<str:product_id>/",
        remove_from_cart_api,
        name="api_remove_from_cart",
    ),

    # Checkout APIs
    path(
        "api/checkout/",
        checkout_detail_api,
        name="api_checkout",
    ),
    path(
        "api/checkout/suggestions/",
        checkout_suggestions_api,
        name="api_checkout_suggestions",
    ),

    # Admin
    path(
        "admin/",
        admin.site.urls,
    ),

    # Django pages
    path(
        "",
        home,
        name="home",
    ),
    path(
        "search/",
        search_page,
        name="search",
    ),
    path(
        "search/autocomplete/",
        autocomplete,
        name="autocomplete",
    ),
    path(
        "assistant/",
        shopping_assistant,
        name="shopping_assistant",
    ),
    path(
        "products/<str:product_id>/",
        product_detail,
        name="product_detail",
    ),

    # Django cart and checkout
    path(
        "cart/",
        cart_detail,
        name="cart",
    ),
    path(
        "cart/add/<str:product_id>/",
        add_to_cart,
        name="add_to_cart",
    ),
    path(
        "cart/remove/<str:product_id>/",
        remove_from_cart,
        name="remove_from_cart",
    ),
    path(
        "checkout/",
        checkout,
        name="checkout",
    ),
]