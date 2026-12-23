from common import C9, L9, M9, Q9, edit_delete
from text import K


def code(o):
    o = K.ops(o)
    edit_delete(o, '''
    def clean_minutes(self):
        minutes = self.cleaned_data["minutes"]
        if not 1 <= minutes <= 600:
            raise forms.ValidationError("Please enter 1 to 600 minutes.")
        return minutes

    def clean_ingredients(self):
        text = self.cleaned_data["ingredients"]
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) < 2:
            raise forms.ValidationError("Write at least 2 ingredients, one on each line.")
        return "\\n".join(lines)
''')


LESSON = K.lesson(L9,
    goal="Complete the CRUD features and check that every recipe has a real ingredient list.",
    analogy="A family recipe book is never finished. You add a page, read it, correct the salt, and sometimes tear out a page. Before tearing, you ask once: are you sure?",
    code=[("recipes/forms.py", "def clean_ingredients", 6, "Your own rule", ["The name must be `clean_` plus the field name.", "Empty lines are removed before we count.", "Always return the cleaned value."])] + C9,
    build=["Add `clean_minutes` and `clean_ingredients` to `RecipeForm`.", "Write the `recipe_update` and `recipe_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A recipe with one ingredient shows an error"],
    mistakes=M9,
    task=["Add an edit page for recipes.", "Add a delete page that asks for confirmation.", "Do not accept recipes with fewer than 2 ingredients.", "Show a success message after each action."],
    done=["You can add, edit and delete a recipe", "A recipe with one ingredient is refused with a clear message"],
    extra="Do not allow a recipe title that has only numbers.", quiz=Q9)
