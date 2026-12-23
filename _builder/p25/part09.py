from common import C9, L9, M9, Q9, edit_delete
from text import K


def code(o):
    o = K.ops(o)
    edit_delete(o, '''
    def clean_servings(self):
        servings = self.cleaned_data["servings"]
        if not 1 <= servings <= 50:
            raise forms.ValidationError("Servings must be from 1 to 50.")
        return servings

    def clean_steps(self):
        text = self.cleaned_data["steps"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please explain the steps in at least 20 characters.")
        return text
''')


LESSON = K.lesson(L9,
    goal="Complete the CRUD features and check that every recipe has useful steps and servings.",
    analogy="In a paper notebook you write with a pencil: you can add, read, correct and rub out. Before rubbing out a full page, you ask your mother first. Our delete page asks too.",
    code=[("notebook/forms.py", "def clean_servings", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "Zero servings would break the maths on Day 13.", "Always return the cleaned value."])] + C9,
    build=["Add `clean_servings` and `clean_steps` to `RecipeForm`.", "Write the `recipe_update` and `recipe_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "Zero servings shows an error"],
    mistakes=M9,
    task=["Add an edit page for recipes.", "Add a delete page that asks for confirmation.", "Accept only 1 to 50 servings.", "Show a success message after each action."],
    done=["You can add, edit and delete a recipe", "A recipe with 0 servings is refused with a clear message"],
    extra="Do not allow a cooking time of more than 24 hours.", quiz=Q9)
