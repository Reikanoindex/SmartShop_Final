from datetime import timedelta

from django.utils import timezone

from .models import ProductView


def product_view_trend(product):
    now = timezone.now()
    recent_start = now - timedelta(days=7)
    previous_start = now - timedelta(days=14)

    events = ProductView.objects.filter(product=product)
    first_view = events.order_by("created_at").values_list(
        "created_at", flat=True
    ).first()

    recent = events.filter(
        created_at__gte=recent_start,
        created_at__lt=now,
    ).count()
    previous = events.filter(
        created_at__gte=previous_start,
        created_at__lt=recent_start,
    ).count()

    # Conservative demo rule, not a statistical significance test.
    enough_data = (
        first_view is not None
        and first_view <= previous_start
        and recent >= 5
        and previous >= 5
    )

    if not enough_data:
        summary = (
            "Insufficient browsing history to describe a trend. "
            f"Recorded page views: {recent} in the latest 7 days "
            f"and {previous} in the previous 7 days."
        )
    else:
        direction = (
            "increased" if recent > previous
            else "decreased" if recent < previous
            else "remained unchanged"
        )
        summary = (
            f"Recorded page views {direction}: {recent} in the latest "
            f"7 days compared with {previous} in the previous 7 days."
        )

    return {
        "source": "SmartShop recorded product-page views",
        "as_of": now.isoformat(),
        "recent_views": recent,
        "previous_views": previous,
        "sufficient_data": enough_data,
        "summary": summary,
        "limitation": (
            "Page views include repeat visits and demonstration activity. "
            "They do not measure unique shoppers, sales or market demand."
        ),
    }
