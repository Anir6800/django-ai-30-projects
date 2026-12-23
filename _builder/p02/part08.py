from common import form_page, lesson8
from text import P

def code(o):
    form_page(o, P, '''
class ItemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Item
        fields = ["kind", "title", "category", "colour", "place", "date", "description"]
        labels = {"kind": "Did you lose it or find it?"}
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 4}),
        }
''')
    o.replace("lostfound/templates/lostfound/item_list.html", '''items</h1>
''', '''items</h1>
  <a class="btn btn-brand" href="{% url 'item_create' %}">Report item</a>
''')
    o.replace("lostfound/views.py", '"heading": "Add an item"', '"heading": "Report an item"')

LESSON = lesson8(P, "Item", "The form shows dropdowns, a date picker and a text box", "Add a placeholder text to the title field.", form_lines=9)
LESSON["title"] = "Forms: report an item"
LESSON["code"][0][4][1:] = ["`DateInput` with `type: date` opens a date picker.", "Fields with `choices` become dropdowns automatically."]
LESSON["mistakes"][2] = ("The saved date is missing in the edit form", "Date pickers need `format=\"%Y-%m-%d\"`.")
