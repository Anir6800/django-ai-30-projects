"""Numbers for the dashboard."""
from django.db.models import Avg, Count, Sum

from market.models import Offer, Product


def dashboard_stats(user):
    mine = user.products.all()
    my_offers = Offer.objects.for_user(user)
    paid = my_offers.filter(product__owner=user, status="paid")
    answer = [offer for offer in my_offers.filter(status="open").select_related("product__owner")
              if offer.next_person() == user]
    statuses = my_offers.values("status").annotate(total=Count("id")).order_by("status")
    names = dict(Offer.STATUSES)
    prices = Product.objects.exclude(status="sold").values("category__name")
    prices = prices.annotate(average=Avg("price")).order_by("-average")
    return {
        "for_sale": mine.exclude(status="sold").count(),
        "sold": mine.filter(status="sold").count(),
        "earned": paid.aggregate(total=Sum("amount"))["total"] or 0,
        "to_answer": len(answer),
        "offer_chart": {
            "labels": [names[row["status"]] for row in statuses],
            "values": [row["total"] for row in statuses],
        },
        "price_chart": {
            "labels": [row["category__name"] for row in prices],
            "values": [round(row["average"]) for row in prices],
        },
    }
