"""Runs one full rewrite and saves it."""
from writer.models import Rewrite

from .ai import rewrite_text
from .grammar import fix_grammar
from .tone import change_tone


def run_rewrite(user, draft):
    fixed, changes = fix_grammar(draft.text)
    demo_text, tone_changes = change_tone(fixed, draft.tone)
    text, source = rewrite_text(draft.text, draft.tone, demo_text)
    return Rewrite.objects.create(
        owner=user, draft=draft, tone=draft.tone, original=draft.text,
        text=text, source=source, changes=changes + tone_changes,
    )
