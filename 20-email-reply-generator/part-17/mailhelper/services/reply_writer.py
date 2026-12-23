"""Writes one full reply and saves it."""
from mailhelper.models import EmailTemplate, Reply

from .ai import write_with_ai
from .intent import detect_intent
from .template_reply import BASIC_BODY, choose_template, template_reply


def run_reply(user, email):
    guess = detect_intent(email.subject, email.body)
    template = choose_template(EmailTemplate.objects.visible_to(user), guess["intent"])
    body = template.body if template else BASIC_BODY
    my_name = user.first_name or user.username.title()
    subject, demo_text = template_reply(email, body, my_name)
    text, source = write_with_ai(email, my_name, demo_text)
    return Reply.objects.create(
        owner=user, email=email, subject=subject, text=text, source=source,
        intent=guess["intent"], words=guess["words"],
        template_name=template.name if template else "Basic text",
    )
