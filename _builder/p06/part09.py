from common import EDIT_LINKS, edit_delete, fill, lesson9
from text import P

def code(o):
    o.append("plantcare/forms.py", '''
    def clean_signs(self):
        text = self.cleaned_data["signs"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text
''')
    edit_delete(o, P)
    o.replace("plantcare/templates/plantcare/disease_detail.html", "    {{ disease.care|linebreaks }}\n", "    {{ disease.care|linebreaks }}\n" + fill(EDIT_LINKS, P))

LESSON = lesson9(P, "Your own rule", "Complete the CRUD features and check that the signs are long enough to be useful.", "clean_signs", 5,
    "Very short signs show an error", "Do not accept signs with fewer than 20 characters.",
    "Short signs are refused with a clear message", "Do not allow the same disease name twice for one crop.")
