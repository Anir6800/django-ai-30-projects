"""Pages and JSON answers for the AI chat."""
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .services import chat
from .services.ai_features import FEATURES


def problem(text, status, **extra):
    return JsonResponse({"error": text, **extra}, status=status)


@require_GET
def chat_history(request):
    if not request.user.is_authenticated:
        return problem("Please log in to chat.", 401)
    messages = request.user.chat_messages.exclude(answer="").values("question", "answer")
    return JsonResponse({"messages": list(messages), "left": messages_left(request.user)})


@require_POST
def chat_send(request):
    if not request.user.is_authenticated:
        return problem("Please log in to chat.", 401)
    question = request.POST.get("question", "").strip()
    if not question or len(question) > 500:
        return problem("Write a question of 1 to 500 letters.", 400)
    share_data = request.POST.get("share") == "yes"
    try:
        answer = chat.ask(request.user, question, share_data)
    except chat.ChatError as error:
        return problem(str(error), 503, left=messages_left(request.user))
    return JsonResponse({"answer": answer, "left": messages_left(request.user)})


@require_POST
def chat_clear(request):
    if not request.user.is_authenticated:
        return problem("Please log in to chat.", 401)
    # The text is deleted. The empty rows stay, so the daily limit still counts them.
    request.user.chat_messages.update(question="", answer="")
    return JsonResponse({"messages": []})


def messages_left(user):
    return max(chat.DAILY_LIMIT - chat.used_today(user), 0)


def ai_page(request):
    """Shows how this project uses AI. The API key is never on this page."""
    example = json.dumps(chat.build_request("What should I pack for a day trip?"), indent=2, ensure_ascii=False)
    return render(request, "travel/ai_page.html", {"features": FEATURES, "example": example})
