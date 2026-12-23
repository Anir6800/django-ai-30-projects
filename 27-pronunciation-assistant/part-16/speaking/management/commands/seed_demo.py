"""Adds sample languages and phrases. Safe to run many times."""
from django.core.management.base import BaseCommand

from speaking.models import Language, Phrase

# (language, code): list of (level, phrase, meaning)
PHRASES = {
    ("English", "en-IN"): [
        ("easy", "Good morning, how are you?", "A polite greeting"),
        ("easy", "Thank you for your help.", "You are grateful to someone"),
        ("medium", "Could you please repeat the question?", "You did not hear or understand"),
        ("medium", "I would like to introduce myself.", "A good start in an interview"),
        ("hard", "The weather is usually beautiful in February.", "Practise usually and February"),
        ("hard", "She sells seashells by the seashore.", "A tongue twister for s and sh"),
    ],
    ("Hindi", "hi-IN"): [
        ("easy", "नमस्ते, आप कैसे हैं?", "Hello, how are you?"),
        ("easy", "मेरा नाम आशा है।", "My name is Asha."),
        ("medium", "मुझे पानी चाहिए।", "I need water."),
        ("medium", "यह बस कहाँ जाती है?", "Where does this bus go?"),
        ("hard", "क्या आप मेरी मदद कर सकते हैं?", "Can you help me?"),
        ("hard", "मैं कंप्यूटर विज्ञान पढ़ता हूँ।", "I study computer science (a man is speaking)."),
    ],
    ("French", "fr-FR"): [
        ("easy", "Bonjour, comment allez-vous ?", "Hello, how are you?"),
        ("easy", "Merci beaucoup.", "Thank you very much."),
        ("medium", "Je voudrais un café, s'il vous plaît.", "I would like a coffee, please."),
        ("medium", "Où est la gare ?", "Where is the train station?"),
        ("hard", "Je ne comprends pas cette question.", "I do not understand this question."),
        ("hard", "Pouvez-vous parler plus lentement ?", "Can you speak more slowly?"),
    ],
    ("Spanish", "es-ES"): [
        ("easy", "Hola, ¿cómo estás?", "Hello, how are you?"),
        ("easy", "Muchas gracias por todo.", "Many thanks for everything."),
        ("medium", "Me gusta aprender idiomas.", "I like to learn languages."),
        ("medium", "¿Dónde está la biblioteca?", "Where is the library?"),
        ("hard", "¿Puede hablar más despacio, por favor?", "Can you speak more slowly, please?"),
        ("hard", "Mañana voy a trabajar en mi proyecto.", "Tomorrow I will work on my project."),
    ],
}


class Command(BaseCommand):
    help = "Add sample languages and phrases"

    def handle(self, *args, **options):
        for (name, code), items in PHRASES.items():
            language, _ = Language.objects.get_or_create(name=name, defaults={"code": code})
            for level, text, meaning in items:
                Phrase.objects.get_or_create(
                    text=text, owner=None, defaults={
                        "language": language, "level": level, "meaning": meaning}
                )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Language.objects.count()} languages, {Phrase.objects.count()} phrases"
        ))
