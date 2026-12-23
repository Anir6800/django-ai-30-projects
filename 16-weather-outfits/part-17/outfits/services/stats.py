"""Numbers for the dashboard."""
from collections import Counter


def dashboard_stats(user):
    plans = list(user.plans.select_related("city")[:20])
    scores = [plan.outfits[0]["score"] if plan.outfits else 0 for plan in plans]
    worn = Counter(
        item["name"] for plan in plans if plan.outfits for item in plan.outfits[0]["items"]
    ).most_common(6)
    return {
        "my_items": user.items.count(),
        "plans": user.plans.count(),
        "average": round(sum(scores) / len(scores)) if scores else 0,
        "score_chart": {
            "labels": [plan.city.name for plan in reversed(plans)],
            "values": scores[::-1],
        },
        "item_chart": {
            "labels": [name for name, _ in worn],
            "values": [total for _, total in worn],
        },
    }
