from common import EDIT_LINKS, edit_delete, fill, lesson9
from text import P

def code(o):
    o.replace("lostfound/forms.py", "from django import forms\n", "from django import forms\nfrom django.utils import timezone\n")
    o.append("lostfound/forms.py", '''
    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate():
            raise forms.ValidationError("The date cannot be in the future.")
        return date

    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text
''')
    edit_delete(o, P)
    o.replace("lostfound/templates/lostfound/item_detail.html", "    {{ item.description|linebreaks }}\n", "    {{ item.description|linebreaks }}\n" + fill(EDIT_LINKS, P))

LESSON = lesson9(P, "Your own rule", "Complete the CRUD features and stop dates that cannot be true.", "clean_date", 5,
    "A future date or a very short description shows an error", "Do not accept a date in the future or a description under 20 characters.",
    "A future date is refused with a clear message", "Do not accept a date that is more than one year old.")
