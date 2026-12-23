"""Numbers for the dashboard."""
from collections import Counter


def dashboard_stats(user):
    rewrites = list(user.rewrites.select_related("draft"))
    recent = rewrites[:10][::-1]  # the last 10 results, oldest first
    counter = Counter(change["name"] for item in rewrites for change in item.changes)
    top = counter.most_common(7)
    total = counter.total()
    return {
        "count": len(rewrites),
        "changes": total,
        "average": round(total / len(rewrites), 1) if rewrites else 0,
        "change_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.draft.title}" for r in recent],
            "values": [len(r.changes) for r in recent],
        },
        "rule_chart": {
            "labels": [name for name, _ in top],
            "values": [number for _, number in top],
        },
    }
