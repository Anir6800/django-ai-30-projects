"""Numbers for the dashboard."""
from collections import Counter

from mailhelper.models import INTENTS, ReceivedEmail


def dashboard_stats(user):
    replies = list(user.replies.select_related("email"))
    answered = {reply.email_id for reply in replies}
    words = [len(reply.text.split()) for reply in replies]
    intents = Counter(reply.intent for reply in replies)
    tones = Counter(reply.email.tone for reply in replies)
    return {
        "count": len(replies),
        "waiting": user.received_emails.exclude(pk__in=answered).count(),
        "average": round(sum(words) / len(words)) if words else 0,
        "intent_chart": chart(INTENTS, intents),
        "tone_chart": chart(ReceivedEmail.TONES, tones),
    }


def chart(choices, counter):
    """Labels and numbers in the same order as the choices."""
    return {
        "labels": [label for _, label in choices],
        "values": [counter[code] for code, _ in choices],
    }
