"""Numbers for the dashboard."""
from collections import Counter

from .summary import percent_shorter


def dashboard_stats(user):
    summaries = list(user.summaries.select_related("document__category"))
    before = sum(item.words_before for item in summaries)
    after = sum(item.words_after for item in summaries)
    recent = summaries[:10][::-1]  # the last 10 summaries, oldest first
    top = Counter(item.document.category.name for item in summaries).most_common(6)
    return {
        "count": len(summaries),
        "words_before": before,
        "shorter": percent_shorter(before, after),
        "line_chart": {
            "labels": [f"{s.created_at:%d %b}: {s.document.title}" for s in recent],
            "values": [s.shorter for s in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
