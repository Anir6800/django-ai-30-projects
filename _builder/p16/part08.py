from common import L8, add_form
from text import K


def code(o):
    o = K.ops(o)
    add_form(o, '["name", "kind", "colour", "warmth", "rain_safe", "occasions"]', '''
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["occasions"] = self.instance.occasion_list()

    def clean_occasions(self):
        return ", ".join(self.cleaned_data["occasions"])
''')
    o.replace("outfits/forms.py", "import ClothingItem\n", "import OCCASIONS, ClothingItem\n")
    o.replace("outfits/forms.py", '''class ItemForm(BootstrapMixin, forms.ModelForm):
''', '''class ItemForm(BootstrapMixin, forms.ModelForm):
    occasions = forms.MultipleChoiceField(
        choices=OCCASIONS, widget=forms.CheckboxSelectMultiple, label="Good for",
    )

''')


LESSON = K.lesson(L8,
    analogy="At a laundry you fill a small slip: shirt, blue, cotton. The worker checks the slip and then takes the shirt. Our form is that slip.",
    code=[("outfits/forms.py", "class ItemForm", 8, "The form class", ["Only the listed `fields` appear.", "`occasions` is changed from a text box to checkboxes."]), ("outfits/forms.py", "def clean_occasions", 2, "Many boxes become one text", ["The ticked boxes arrive as a list.", "We save them as `college, home` in one column."])] + L8["code"][1:2],
    build=["Create `outfits/forms.py` with `ItemForm`.", "Show the occasions as checkboxes and join them in `clean_occasions`.", "Write the `item_create` view.", "Add `items/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add item button on the list page."],
    expected=["The form shows six fields, with checkboxes for occasions", "Saving opens the new item's page", "An item without a name or occasion is not accepted"],
    extra="Show warmth as five radio buttons, not as a dropdown.")
