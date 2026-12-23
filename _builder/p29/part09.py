from common import EDIT_LINKS, edit_delete, fill, lesson9
from text import P

def code(o):
    o.append("plantid/forms.py", '''
    def clean_care(self):
        text = self.cleaned_data["care"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text
''')
    edit_delete(o, P)
    o.replace("plantid/templates/plantid/plant_detail.html", "    {{ plant.care|linebreaks }}\n", "    {{ plant.care|linebreaks }}\n" + fill(EDIT_LINKS, P))

LESSON = lesson9(P, "Your own rule", "Complete the CRUD features and check that the care tips are long enough to be useful.", "clean_care", 5,
    "Very short care tips show an error", "Do not accept care tips with fewer than 20 characters.",
    "Short care tips are refused with a clear message", "Do not allow two plants with the same name.")
