"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Count

from captions.models import MOODS, Suggestion


def dashboard_stats(user):
    posts = user.posts.all()
    moods = posts.values("mood").annotate(total=Count("id")).order_by("-total")
    names = dict(MOODS)
    tags = Counter(tag for post in posts for tag in post.hashtags.split())
    top = tags.most_common(6)
    return {
        "posts": posts.count(),
        "ready": posts.exclude(caption="").count(),
        "suggestions": Suggestion.objects.filter(post__owner=user).count(),
        "mood_chart": {
            "labels": [names[row["mood"]] for row in moods],
            "values": [row["total"] for row in moods],
        },
        "tag_chart": {
            "labels": [tag for tag, _ in top],
            "values": [total for _, total in top],
        },
    }
