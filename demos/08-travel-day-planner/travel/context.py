from django.conf import settings


def chat(request):
    """Gives every template the value chat_ready. We never send the key itself."""
    return {"chat_ready": bool(settings.GEMINI_API_KEY)}
