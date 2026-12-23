from common import *

more, LESSON = part9("body", '''
    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        names = set(re.findall(r"\\{(\\w+)\\}", body))
        if "points" not in names:
            raise forms.ValidationError("Write {points} where your own answer should go.")
        if names - PLACEHOLDERS:
            raise forms.ValidationError("Use only {name}, {topic} and {points}.")
        return body
''', rule="templates without {points}", n_clean=8, extra="Do not allow a name that has only numbers.",
    shell_after="    {{ template.body|linebreaks }}\n",
    code=[(F, "def clean_body", 8, "Your own rule", ["`findall` collects all words inside `{ }`.", "`names - PLACEHOLDERS` leaves only the unknown words.", "Always return the cleaned value."]),
          (V, "def <<e>>_update", 9, "Edit an existing <<eh>>", ["`instance=<<v>>` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          (V, "def <<e>>_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    task=["Add an edit page for email templates.", "Add a delete page that asks for confirmation.", "Refuse a template without {points}.", "Show a success message after each action."],
    build=["Add `PLACEHOLDERS` and `clean_body` to `TemplateForm`.", "Write the `email_template_update` and `email_template_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."])


def code(o):
    o.replace(F, '''from django import forms

from .models import EmailTemplate
''', '''import re

from django import forms

from .models import EmailTemplate

# These words can stand in { } inside a template. The app fills them.
PLACEHOLDERS = {"name", "topic", "points"}
''')
    o.replace(F, '''        widgets = {"body": forms.Textarea(attrs={"rows": 8})}
''', '''        widgets = {"body": forms.Textarea(attrs={"rows": 8})}
        help_texts = {
            "body": "Write {points} where your answer should go. You can also use {name} and {topic}.",
        }
''')
    more(o)
