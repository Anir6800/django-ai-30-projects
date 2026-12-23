from common import C9, L9, M9, Q9, edit_delete
from text import K


def code(o):
    o = K.ops(o)
    edit_delete(o, '''
    def clean(self):
        data = super().clean()
        if data.get("kind") == "accessory" and data.get("warmth") == 5:
            raise forms.ValidationError("For an accessory, choose warmth 4 or less.")
        return data

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 3:
            raise forms.ValidationError("Please write a clear name, for example Blue Jeans.")
        return name
''')


LESSON = K.lesson(L9,
    goal="Complete the CRUD features and check that every item makes sense.",
    analogy="You buy a shirt, find it in the cupboard, repair a button, and one day give it away. Before you give it away, you check the pockets once more.",
    code=[("outfits/forms.py", "def clean(self)", 11, "Your own rules", ["`clean()` checks two fields together.", "`clean_name` checks one field. The name is `clean_` plus the field.", "Always return the cleaned value."])] + C9,
    build=["Add `clean` and `clean_name` to `ItemForm`.", "Write the `item_update` and `item_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form with the right occasions ticked", "A green message appears after each change", "A very short name shows an error"],
    mistakes=M9,
    task=["Add an edit page for items.", "Add a delete page that asks for confirmation.", "Do not accept names under 3 letters.", "Show a success message after each action."],
    done=["You can add, edit and delete an item", "A wrong form is refused with a clear message"],
    extra="Do not allow two items with the same name.", quiz=Q9)
