def code(o):
    o.write("speaking/admin.py", '''
from django.contrib import admin

from .models import Language, Phrase


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ["name", "code"]
    search_fields = ["name"]


@admin.register(Phrase)
class PhraseAdmin(admin.ModelAdmin):
    list_display = ["text", "language", "level", "created_at"]
    list_filter = ["language", "level"]
    search_fields = ["text", "meaning"]
''')
    o.write("speaking/management/__init__.py", "")
    o.write("speaking/management/commands/__init__.py", "")
    o.write("speaking/management/commands/seed_demo.py", '''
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
                    text=text, defaults={
                        "language": language, "level": level, "meaning": meaning}
                )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Language.objects.count()} languages, {Phrase.objects.count()} phrases"
        ))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("speaking/admin.py", "@admin.register(Phrase)", 5, "Show phrases in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          ("speaking/management/commands/seed_demo.py", "def handle", 8, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Django saves Hindi and accents without extra work."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `speaking/admin.py`.", "Create the folders `speaking/management/commands/`. Put an empty `__init__.py` in `management` and in `commands`.", "Write `seed_demo.py` and save it as UTF-8.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 4 languages, 24 phrases`", "Languages and Phrases are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Hindi text shows as `???`", "Save the file with UTF-8 encoding in VS Code."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Language and Phrase in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds languages and phrases.", "Add one more phrase from the admin panel."],
    done=["You can filter phrases by language in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add Gujarati, Marathi or Tamil with 3 phrases that you know well.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
